// The start program of a game on Windows, all but the game's names. Part of the setup kit, with StartWindow.cs, GameFolder.cs and DiscImage.cs, and
// built with them (C# 5, the compiler that every Windows has) and with a few lines of the game's own:
//
//     class Launcher {
//         [STAThread] static int Main(string[] command) {
//             return new StartProgram("Some Game Recomp", "SomeGameRecomp", "SOME_GAME", "SomeGame.ps2", "Some Game, Europe, SLES-00000", "SLES_000.00") {
//                 Kinds = "*.iso;*.bin", Note = "More is in the menu under F1.", List = "what scripts/start_settings.py printed",
//                 Help = new[] {"[--controls classic|wheel]"}}.Run(command);
//         }
//     }
//
// The EXE carries a ZIP as its resource "Support": portable.ps1, which fetches the build tools, and tools\desktop.py, which sets the game up and starts
// it. docs/start-program.md says what the three expect of each other: options, messages, exit codes and the folder.
//
// It comes from the start programs of my ports, most of all WRC 3, WRC II Extreme, Rumble Racing, Enthusia and Kaido Battle 2 (MIT, PipeKnight).
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.IO.Pipes;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

public class StartProgram {
    public const int Failed = 1, Running = 3, NeedTools = 8;  // exit codes, of tools\desktop.py too

    readonly string title, variable, card, expected;
    readonly string[] programs, serials;

    // For the game to fill in
    public string Kinds = "*.iso";                     // the disc images that "Browse..." shows
    public string Note = "";                           // the lines under the settings in the window
    public string List = "";                           // the settings that the window shares with F1, as scripts/start_settings.py prints them
    public StartWindow.Setting[] Own = new StartWindow.Setting[0];  // settings that are options of tools\desktop.py instead
    public string[] Help = new string[0];              // the game's own options, a line each
    public string[] Places = new string[0];            // more lines for --where, such as "Quick saves 60 Hz|quick saves 60 Hz"
    public string[] Tools = {@"llvm-mingw\bin", "ninja", "python"};  // the folders of the build tools for PATH; CMake's comes before them
    public string Download = "the build tools";        // what has to be fetched again after an update, such as "about 115 MB of build tools"
    public readonly GameFolder Folder;

    // What asks the player. Only tests put something else here.
    public Func<string, bool, bool> Message;           // the text, and whether there is a choice; returns false for Cancel
    public Func<StartWindow, string, string> Window = (window, image) => window.Show(ref image) ? image : null;
    public Func<GameFolder, string, string> Place = (folder, from) => folder.Ask(from);
    public Func<Keys> Held = () => Control.ModifierKeys;

    // files: the name of the game's folder. variable: the first part of the names of the game's environment variables. card: the memory card's file.
    // expected: the right disc in words. programs: what the accepted discs start, such as SLES_000.00,
    // and behind a | the serial number where it does not follow from that: LOADER.00|SLES-00000. The space is what my ports needed with their
    // build tools: 2.5 GB for the setup, half a GB afterwards.
    public StartProgram(string title, string files, string variable, string card, string expected, params string[] programs)
        : this(title, files, variable, card, 2560L << 20, 512L << 20, expected, programs) {}

    public StartProgram(string title, string files, string variable, string card, long needed, long kept, string expected, params string[] programs) {
        this.title = title;
        this.variable = variable;
        this.card = card;
        this.expected = expected;
        this.programs = Array.ConvertAll(programs, program => program.Split('|')[0]);
        serials = Array.ConvertAll(programs, program => program.Contains("|") ? program.Split('|')[1] : program.ToUpperInvariant().Replace('_', '-').Replace(".", ""));
        name = files;
        Folder = new GameFolder(title, files, needed, kept, "cache", card, "keys.ini", "disc.txt") {Card = card};
        Message = (text, choice) => MessageBox.Show(text, title, choice ? MessageBoxButtons.OKCancel : MessageBoxButtons.OK) != DialogResult.Cancel;
    }

    readonly string name;
    string logs;     // where a failure is written down; null as long as it is none of the setup
    bool told;       // somebody else said where the files go
    string tmp, plain;

    // --- Windows ---

    [DllImport("kernel32.dll")]
    static extern uint GetConsoleProcessList(uint[] list, uint size);

    [DllImport("kernel32.dll")]
    static extern bool FreeConsole();

    [DllImport("kernel32.dll")]
    static extern bool SetStdHandle(int which, IntPtr handle);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    static extern IntPtr CreateJobObject(IntPtr security, string name);

    [DllImport("kernel32.dll")]
    static extern bool SetInformationJobObject(IntPtr job, int kind, byte[] limits, uint size);

    [DllImport("kernel32.dll")]
    static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);

    // Whoever ends this program ends only this one process. Windows then ends the installer, the setup or the game with it, because nobody else holds
    // the job. Without that they would go on unseen, and the next start would wait for them.
    static IntPtr together;
    static bool EndTogether(bool wanted) {
        var limits = new byte[144];  // JOBOBJECT_EXTENDED_LIMIT_INFORMATION of a 64-bit program
        if (wanted) limits[17] = 0x20;  // LimitFlags at 16: JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE, 0x2000
        return SetInformationJobObject(together, 9, limits, (uint)limits.Length);
    }

    static void TieTogether() {
        together = CreateJobObject(IntPtr.Zero, null);
        if (together == IntPtr.Zero || !EndTogether(true) || !AssignProcessToJobObject(together, Process.GetCurrentProcess().Handle))
            Console.Error.WriteLine("The parts of the setup are not tied together");
    }

    static AnonymousPipeServerStream input;  // stays open as long as this program runs

    // Once FreeConsole has closed the console, the number of its input means nothing, and whoever started this program can leave such a number too.
    // Python then fails with "[WinError 50] The request is not supported". No program behind this one reads its input, so all get an empty one.
    static void EmptyInput() {
        input = new AnonymousPipeServerStream(PipeDirection.Out, HandleInheritability.Inheritable);
        if (SetStdHandle(-10, input.ClientSafePipeHandle.DangerousGetHandle())) input.SafePipeHandle.Close();
    }

    static string Quote(string value) {
        return "\"" + Regex.Replace(value, "(\\\\*)(\"|$)", m => m.Groups[1].Value + m.Groups[1].Value + (m.Groups[2].Length == 0 ? "" : "\\\"")) + "\"";
    }

    static int Start(string file, List<string> args, bool quiet) {
        var start = new ProcessStartInfo(file, String.Join(" ", args.ConvertAll(Quote)));
        start.UseShellExecute = false;
        start.CreateNoWindow = start.RedirectStandardOutput = start.RedirectStandardError = quiet;
        using (var child = Process.Start(start)) {
            if (quiet) {  // without a console the messages have to be passed on to whoever started this program
                var said = new[] {child.StandardOutput.BaseStream.CopyToAsync(Console.OpenStandardOutput()),
                    child.StandardError.BaseStream.CopyToAsync(Console.OpenStandardError())};
                try { Task.WaitAll(said); } catch (AggregateException) {}
            }
            child.WaitForExit();
            return child.ExitCode;
        }
    }

    // --- why it failed ---

    const string Begin = "The setup stopped: ";  // the setup begins the last lines of its log with these words too

    // The words for a program that Windows does not start
    static string Refused(Exception e) {
        var refused = e as Win32Exception;
        int code = refused == null ? 0 : refused.NativeErrorCode;
        if (code == 5) return " Windows refused to start a program (error 5, access denied). A security program, such as a virus scanner, may have stopped it.";
        if (code == 225 || code == 226) return " A virus scanner on this computer stopped a program (Windows error " + code + ").";
        if (code == 577 || code == 1260 || code == 4551) return " A security feature of Windows, such as Smart App Control, stopped a program (Windows error " + code + ").";
        return "";
    }

    // The last line of a setup that failed before tools\desktop.py could write a log of it
    string Record(string reason) {
        string said = Begin + Regex.Replace(reason.Trim(), @"\s+", " ");
        try {
            Directory.CreateDirectory(logs);
            File.WriteAllText(Path.Combine(logs, "setup-" + DateTime.Now.ToString("yyyyMMdd-HHmmss", CultureInfo.InvariantCulture) + ".log"),
                title + " " + Version() + ", setup\n" + Environment.OSVersion + "\n" + said + "\n");
        } catch (IOException) {} catch (UnauthorizedAccessException) {}
        return said;
    }

    // What the setup that began then wrote at the end of its log, or null
    string Reason(DateTime since) {
        try {
            if (logs == null || !Directory.Exists(logs)) return null;
            foreach (string file in Directory.GetFiles(logs, "setup-*.log")) {
                if (File.GetLastWriteTimeUtc(file) < since) continue;
                string text = File.ReadAllText(file);
                int at = text.LastIndexOf(Begin, StringComparison.Ordinal);
                if (at >= 0) return text.Substring(at).Trim();
            }
        } catch (IOException) {} catch (UnauthorizedAccessException) {}
        return null;
    }

    // A setup that stops for lack of space can go on elsewhere, unless somebody else chose the folder
    string Elsewhere(string said) {
        return told || !Regex.IsMatch(said, @"drive is full|MB are free on the drive|not enough free disk space|not enough space", RegexOptions.IgnoreCase) ? "" :
            "\n\nTo move the game's files to another drive, hold Shift while you start this program.";
    }

    // --- the build tools ---

    // CMake reads its own folder as a pattern, so with square brackets in the path it does not find its list of compilers. The short name of the folder
    // helps on Windows, if the drive has such names, but not under Wine, where CMake gets the long one back. A copy without the manual always works.
    string CMake(string portable) {
        string root = Path.Combine(portable, "cmake");
        if (root.Contains("[")) {
            string copy = Path.Combine(tmp.Contains("[") ? plain : tmp, "cmake");
            if (copy.Contains("[")) throw new IOException("CMake needs a temporary folder without square brackets.");
            foreach (string file in Directory.EnumerateFiles(root, "*", SearchOption.AllDirectories)) {
                string inside = file.Substring(root.Length + 1), target = Path.Combine(copy, inside);
                if (Regex.IsMatch(inside, @"^(doc|man)\\|\\Help\\") || File.Exists(target)) continue;
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                File.Copy(file, target);
            }
            root = copy;
        }
        return Path.Combine(root, "bin");
    }

    // play: only what a finished game needs
    void Install(string portable, bool play) {
        string powershell = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe"), reason = Path.Combine(tmp, "reason.txt"), fetched = Path.Combine(tmp, "fetched.txt"), key;
        Environment.SetEnvironmentVariable("PSModulePath", Path.Combine(Path.GetDirectoryName(powershell), "Modules"));  // those of PowerShell 7 do not load there
        Environment.SetEnvironmentVariable("SETUP_REASON", reason);
        Environment.SetEnvironmentVariable("SETUP_FETCHED", fetched);
        File.Delete(fetched);
        using (var hash = SHA256.Create()) key = BitConverter.ToString(hash.ComputeHash(Encoding.UTF8.GetBytes(Path.GetFullPath(portable).ToUpperInvariant())));
        int status;
        using (var gate = new Mutex(false, @"Local\" + name + ".Tools." + key)) {  // two first starts at once must not unpack into the same folder
            try {
                if (!gate.WaitOne(0)) {
                    Console.WriteLine("Another start is installing the build tools; waiting for it");
                    if (!gate.WaitOne(TimeSpan.FromMinutes(30))) throw new TimeoutException("Another installation of the build tools is still running.");
                }
            } catch (AbandonedMutexException) {}
            try {
                var options = new List<string> {"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned", "-File", Path.Combine(tmp, "portable.ps1"), "-Dir", portable, "-ForGame"};
                if (play) options.Add("-Play");
                status = Start(powershell, options, false);
            } finally {
                gate.ReleaseMutex();
            }
        }
        if (status != 0) throw new InvalidOperationException("The build tools could not be installed" +
            (File.Exists(reason) ? ": " + File.ReadAllText(reason) : " (PowerShell ended with code " + status + "); see the messages above."));
        // The part of the bar that the tools took, when any had to be fetched: the setup goes on from there
        Environment.SetEnvironmentVariable(variable + "_SETUP_FROM", File.Exists(fetched) ? File.ReadAllText(fetched).Trim() : null);
    }

    // --- the start ---

    static string Version() {
        var version = Assembly.GetExecutingAssembly().GetCustomAttribute<AssemblyInformationalVersionAttribute>();
        return version == null ? "without a version" : version.InformationalVersion;
    }

    // The word after an option, or null. Another option is no value.
    static string Option(List<string> args, string option) {
        int i = args.IndexOf(option);
        return i >= 0 && i + 1 < args.Count && !args[i + 1].StartsWith("--") ? args[i + 1] : null;
    }

    string Wrong(string image) { return DiscImage.Wrong(image, expected, programs); }

    static string Line(string file) {
        try { return File.Exists(file) ? File.ReadAllText(file).Trim() : ""; } catch (IOException) {} catch (UnauthorizedAccessException) {}
        return "";
    }

    string About { get {
        return title + "\r\n\r\nEverything of the game is in this folder: memory card, keys, quick saves, logs, the build tools and the compiled game.\r\n" +
            "To remove the game, delete this folder. " + name + ".txt in %LOCALAPPDATA% only says where the folder is.\r\n" +
            "To move it, hold Shift while you start the program, or start the program with --move.\r\n" +
            "To see the start window again after switching it off, hold Ctrl while you start the program, or start the program with --settings.\r\n";
    } }

    void PrintHelp() {
        Console.WriteLine(title + " --disc IMAGE [--inspect-disc | --prepare | --direct]");
        Console.WriteLine("  IMAGE is your own disc: " + expected + " (" + Kinds.Replace("*", "").Replace(";", ", ") + ")");
        Console.WriteLine("  --inspect-disc only looks at the disc image, --prepare sets the game up without starting it, --direct starts it without any setup");
        Console.WriteLine("  --settings shows the start window, also when it is switched off");
        Console.WriteLine("  --move [DIR] moves the game's files to another folder; without DIR a window asks for it");
        Console.WriteLine("  --where lists where the game's files are");
        Console.WriteLine("  [--data-dir DIR] [--setup-dir DIR]");
        foreach (string line in Help) Console.WriteLine("  " + line);
    }

    void PrintPlaces(string data, string setup) {
        string at = data ?? Folder.Usual;
        var lines = new List<string> {"Everything|", "Memory card|" + card, "Keys|keys.ini", "Quick saves|states"};
        lines.AddRange(Places);
        lines.AddRange(new[] {"Logs|logs", @"Build tools|cache\portable", "Compiled game|" + (setup == null ? @"cache\setup" : Path.GetFullPath(setup)), "Temporary files|" + (told ? Path.GetTempPath() : @"cache\temp")});
        foreach (string line in lines) Console.WriteLine(line.Split('|')[0].PadRight(19) + Path.Combine(at, line.Split('|')[1]));  // a whole path stays as it is
        if (data == null) Console.WriteLine("Nothing is there yet. The first start asks for the folder.");
    }

    int Move(string from, string to) {
        if (from == null || !Directory.Exists(from)) throw new IOException("There are no files of the game to move yet.");
        GameFolder.CheckNotRunning(from);
        bool ask = to == null;
        if (ask && (to = Place(Folder, from)) == null) return 0;
        to = Folder.Move(from, to, Console.WriteLine);
        Console.WriteLine("The game's files are in " + to);
        if (ask) Message("The game's files are now in\n" + to + (Directory.Exists(from) ? "\n\nSome files could not be deleted and are still in\n" + from : ""), false);
        return 0;
    }

    public int Run(string[] command) {
        var args = new List<string>(command);
        if (args.Contains("--version")) {
            Console.WriteLine(title + " " + Version());
            return 0;
        }
        if (args.Contains("--help") || args.Contains("-h")) {
            PrintHelp();
            return 0;
        }
        bool asked = args.Remove("--settings"), interactive = args.Count == 0, moving = args.Contains("--move"), direct = args.Contains("--direct");
        bool boxes = interactive || (moving && args.Count == 1);  // somebody sits there who may not see the console
        // A launcher starts the finished game: no empty console window of our own beside it. One that somebody else uses, such as a terminal, stays.
        bool quiet = direct && GetConsoleProcessList(new uint[2], 2) < 2;
        if (quiet) FreeConsole();
        EmptyInput();
        plain = tmp = Path.Combine(Path.GetTempPath(), "ps2-" + Guid.NewGuid().ToString("N"));
        IDisposable held = null;
        try {
            string data = Option(args, "--data-dir");
            told = data != null;  // RecompLauncher and whoever else says where; then nothing here changes
            data = told ? Path.GetFullPath(data) : Folder.Find(interactive);
            if (args.Contains("--where")) {
                PrintPlaces(data, Option(args, "--setup-dir"));
                return 0;
            }
            if (moving || (interactive && data != null && Held() == Keys.Shift)) {
                boxes = boxes || interactive;
                return Move(data, Option(args, "--move"));
            }
            if (interactive && data != null && GameFolder.Held(data)) {  // before the window: what it keeps would be lost when the game ends
                Message("The game or its setup is still running. Close it before you start it again.", false);
                return Running;
            }
            if (data == null && !interactive) data = Folder.Usual;
            string remembered = data == null ? "" : Path.Combine(data, "disc.txt");
            StartWindow window = null;
            if (interactive) {  // the disc image and the settings of the last time, or ask
                string image = Line(remembered);
                window = new StartWindow(title, "Your disc image: " + expected, Note, Wrong, Own) {Kinds = Kinds};
                window.Add(List);
                if (data != null) window.Load(Path.Combine(data, "start.txt"), Path.Combine(data, "keys.ini"));
                if (window.Always || asked || Held() == Keys.Control || !File.Exists(image) || Wrong(image) != null) image = Window(window, image);
                if (image == null) return 0;  // closed
                args.AddRange(new[] {"--disc", image});
                args.AddRange(window.Arguments());
            }
            string disc = Option(args, "--disc");
            if (disc == null && !args.Contains("--disc") && !args.Contains("--inspect-disc") && File.Exists(Line(remembered)))  // only options given: the image of the last time
                args.AddRange(new[] {"--disc", disc = Line(remembered)});
            if (disc == null) throw new ArgumentException("No disc image known yet: add --disc IMAGE, or start once without options and choose it");
            string wrong = Wrong(disc);
            if (wrong != null) {
                if (args.Contains("--prepare")) Console.WriteLine("wrong-input game " + wrong);  // RecompLauncher asks again
                throw new InvalidDataException(wrong);
            }
            if (args.Contains("--inspect-disc")) {
                string starts = DiscImage.Read(disc).Program;
                Console.WriteLine(serials[Array.FindIndex(programs, program => String.Equals(program, starts, StringComparison.OrdinalIgnoreCase))]);
                return 0;
            }
            if (interactive) {
                if (data == null) {  // the first start: where do the files go?
                    data = Place(Folder, null);
                    if (data == null) return 0;
                    Folder.Remember(data);
                }
                Directory.CreateDirectory(data);
                File.WriteAllText(Path.Combine(data, "disc.txt"), disc);
                File.WriteAllText(Path.Combine(data, GameFolder.About), About);
                string unkept = window.Save(Path.Combine(data, "start.txt"), Path.Combine(data, "keys.ini"));
                if (unkept != null) Console.Error.WriteLine(unkept);
            }
            if (!direct) logs = Path.Combine(data, "logs");  // from here on a failure is one of the setup
            if (!told) {  // temporary files, those of the build tools and of the game included, stay in the one folder as well
                Console.WriteLine("The game's files are in " + data);
                if (interactive) Console.WriteLine("To move them, hold Shift while you start this program, or start it with --move.");
                if (interactive && !window.Always) Console.WriteLine("To see the start window again, hold Ctrl while you start this program, or start it with --settings.");
                tmp = GameFolder.Temporary(data, out held);
                Environment.SetEnvironmentVariable("TEMP", tmp);
                Environment.SetEnvironmentVariable("TMP", tmp);
                Environment.SetEnvironmentVariable("PSModuleAnalysisCachePath", Path.Combine(tmp, "modules"));
            }
            return Play(args, data, direct, quiet, interactive);
        } catch (Exception e) {
            string said = logs == null ? "Error: " + e.Message : Record(e.Message + Refused(e));
            Console.Error.WriteLine(said);
            if (boxes) Message((logs == null ? e.Message : said) + Elsewhere(said), false);
            return Failed;
        } finally {
            if (held != null) held.Dispose();
            foreach (string made in new[] {tmp, plain})
                try { if (Directory.Exists(made)) Directory.Delete(made, true); } catch (IOException) {} catch (UnauthorizedAccessException) {}
        }
    }

    int Play(List<string> args, string data, bool direct, bool quiet, bool interactive) {
        DateTime begun = DateTime.UtcNow;
        TieTogether();
        Directory.CreateDirectory(tmp);
        using (var resource = Assembly.GetExecutingAssembly().GetManifestResourceStream("Support")) {
            if (resource == null) throw new InvalidOperationException("This program is not complete: its support files are missing.");
            using (var archive = new ZipArchive(resource)) archive.ExtractToDirectory(tmp);
        }
        Environment.SetEnvironmentVariable(variable + "_DATA", data);
        string portable = Path.Combine(data, @"cache\portable"), python = Path.Combine(portable, @"python\python.exe");
        // A finished setup may delete the tools that only a setup needs, and says so in this file
        string tidied = Path.Combine(portable, "tidied.txt");
        bool play = File.Exists(tidied);
        // UTF-8 for all that Python reads and prints. In the old code page of Windows some letters of a folder's name stop the setup.
        args.InsertRange(0, new[] {"-I", "-X", "utf8", "-B", Path.Combine(tmp, @"tools\desktop.py")});
        string system = Environment.SystemDirectory;
        int code;
        for (;;) {
            if (!direct) {
                Install(portable, play);
                if (!play && File.Exists(tidied)) File.Delete(tidied);  // only now, so that a finished game still starts when the tools could not be fetched
            }
            if (!File.Exists(python)) throw new InvalidOperationException(direct ? "The game is not prepared yet; run --prepare"
                : "The build tools lack python.exe, although they were installed. A virus scanner may have removed it.");
            var path = new List<string>();
            if (!direct && !play) path.Add(CMake(portable));
            foreach (string tool in Tools) path.Add(Path.Combine(portable, tool));
            path.Add(system);
            Environment.SetEnvironmentVariable("PATH", String.Join(";", path));
            Environment.SetEnvironmentVariable("CXX", "clang++");
            Environment.SetEnvironmentVariable(variable + "_TOOLS", play ? "tidied" : null);
            code = Start(python, args, quiet);
            if (code != NeedTools || !play || direct) break;
            string again = "The game has to be compiled again, because of an update or because its files changed. That needs " + Download + " from the internet.";
            Console.WriteLine(again);
            Console.WriteLine("progress 0.00 Downloading " + Download);
            if (interactive && !Message(again + "\n\nMemory card, keys and quick saves stay as they are.", true)) return 0;
            play = false;
        }
        EndTogether(false);  // the player's editor with keys.ini, opened from the game, belongs to the job too: it stays open
        if (code == 0 || !interactive) return code;
        string reason = code == Running ? null : Reason(begun);
        if (code == Running) Message("The game is already running. Close it before you start it again.", false);
        else if (reason != null) Message(reason + "\n\nThis is also in the newest file in " + logs + Elsewhere(reason), false);
        else Message(title + " stopped with an error. The console window and the logs folder in\n" + data + "\nsay why.", false);
        return code;
    }
}
