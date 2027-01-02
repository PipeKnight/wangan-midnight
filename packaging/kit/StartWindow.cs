// The window before the game on Windows: the disc image and the settings. Part of the setup kit: a game's own start program compiles this file as it
// is (C# 5, the compiler that every Windows has) and hands it its names. The form comes from my start windows of WRC: Rally Evolved, WRC II Extreme,
// Kaido Battle 2 and Rumble Racing (MIT, PipeKnight).
//
//     var window = new StartWindow(Title, "Your disc image (Europe, SLES-53191), .iso or .bin", note,
//         image => DiscImage.Wrong(image, "Kaido Racer, Europe, SLES-53191", "SLES_531.91"), own settings...) {Kinds = "*.iso;*.bin"};
//     window.Add(list);                       // what scripts/start_settings.py printed for this game
//     window.Load("start.txt", keys);         // keys: the keys.ini beside the memory card, which need not be there yet
//     if (!window.Show(ref image)) return;    // closed
//     string problem = window.Save("start.txt", keys);   // null: all is kept
//
// The settings of the list are lines of keys.ini, the same ones that F1 shows and writes. So the window shows what was chosen last, wherever that was.
// Only a setting that the player changes is written. A setting of the game's own start program has options instead and is kept in start.txt.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Text;
using System.Windows.Forms;

public class StartWindow {
    // One line of the window. A choice is "text" or "text|options", where the options go to the game's start program; the first choice is the one
    // without a file.
    public class Setting {
        public readonly string Name, Label;
        public string[] Texts, Options;
        public int Chosen;
        public Setting(string name, string label, params string[] choices) {
            Name = name;
            Label = label;
            Texts = Array.ConvertAll(choices, choice => choice.Split('|')[0]);
            Options = Array.ConvertAll(choices, choice => choice.Contains("|") ? choice.Split('|')[1] : "");
        }
    }

    // A line of keys.ini
    class Kept : Setting {
        readonly List<string> values = new List<string>(), words = new List<string>();
        string preset, unset;  // the value that counts without a line, or the words for it
        string[] older;        // an older line for the same: its name, its word, the value that it means
        string[] shown;        // the values behind Texts, null for the first one when nothing is written for it
        int before;

        public Kept(string line, string label) : base(line, label) {}

        public void Say(string[] part) {
            if (part[0] == "default") preset = part[1];
            else if (part[0] == "unset") unset = part[1];
            else if (part[0] == "older") older = new[] {part[1], part[2], part[3]};
            else if (part[0] == "choice") { values.Add(part[1]); words.Add(part[2]); }
            else throw new FormatException("the list of settings has a line that this window does not know: " + part[0]);
        }

        static bool Same(string a, string b) {
            a = KeysFile.Squash(a);
            b = KeysFile.Squash(b);
            return a == b || (a == "1" && b == "on") || (a == "0" && b == "off");
        }

        public void Read(string text) {
            string now = KeysFile.Value(text, Name), old = older == null ? null : KeysFile.Value(text, older[0]);
            // The game keeps both in step. When they disagree, somebody changed the older one later, and the game goes by that one.
            if (old != null && (now == null || Same(old, older[1]) != Same(now, older[2]))) now = Same(old, older[1]) ? older[2] : values[0];
            int at = now == null ? (preset == null ? -1 : values.IndexOf(preset)) : values.FindIndex(value => Same(now, value));
            var texts = new List<string>(words);
            var behind = new List<string>(values);
            if (at < 0) {  // nothing chosen yet, or something that only F1 offers
                texts.Insert(0, now == null ? unset : "As set in the game: " + now);
                behind.Insert(0, null);
                at = 0;
            }
            Texts = texts.ToArray();
            Options = new string[Texts.Length];
            shown = behind.ToArray();
            Chosen = before = at;
        }

        public string Write(string text) {
            if (Chosen == before || shown[Chosen] == null) return text;
            text = KeysFile.With(text, Name, shown[Chosen]);
            if (older != null && KeysFile.Value(text, older[0]) != null) text = KeysFile.With(text, older[0], shown[Chosen] == older[2] ? older[1] : "off");
            return text;
        }
    }

    // keys.ini as the game reads and changes it (host/keymap.cpp): names without regard to case, blanks and signs, the last line of a name counts,
    // everything else stays as it is.
    static class KeysFile {
        public const string AppMark = "# written by the app before the first start";  // the game adds the rest of the file then
        static readonly Encoding bytes = Encoding.GetEncoding(28591);  // every byte comes back as it was

        public static string Squash(string text) {
            var all = new StringBuilder();
            foreach (char c in text)
                if ((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z')) all.Append(c);
                else if (c >= 'A' && c <= 'Z') all.Append((char)(c + 32));
            return all.ToString();
        }

        static bool Is(string row, string name) {
            row = row.Trim();
            return row.Length > 0 && "#;[".IndexOf(row[0]) < 0 && row.IndexOf('=') > 0 && Squash(row.Substring(0, row.IndexOf('='))) == Squash(name);
        }

        public static string Value(string text, string name) {
            string found = null;
            foreach (string row in text.Split('\n')) {
                if (!Is(row, name)) continue;
                found = row.Substring(row.IndexOf('=') + 1);
                if (found.Contains(" #")) found = found.Substring(0, found.IndexOf(" #"));
                found = found.Trim();
            }
            return found;
        }

        public static string With(string text, string name, string value) {
            string line = name + " = " + value;
            var rows = new List<string>(text.Split('\n'));
            int at = rows.FindLastIndex(row => Is(row, name));
            if (at >= 0) rows[at] = line + (rows[at].EndsWith("\r") ? "\r" : "");
            else if (rows[rows.Count - 1].Length == 0) rows.Insert(rows.Count - 1, line);
            else rows.AddRange(new[] {line, ""});
            return string.Join("\n", rows);
        }

        public static string Read(string file) { return File.Exists(file) ? bytes.GetString(File.ReadAllBytes(file)) : ""; }

        // Under another name first, so that a full disk or a power cut leaves the old file
        public static void Write(string file, string text) {
            string part = file + ".new";
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(file)));
            File.WriteAllBytes(part, bytes.GetBytes(text));
            try {
                if (File.Exists(file)) File.Replace(part, file, null);
                else File.Move(part, file);
            } catch (Exception) {
                File.Delete(part);
                throw;
            }
        }
    }

    readonly string title, disc, note;
    readonly Func<string, string> wrong;  // says what is wrong with an image, null if it is the right disc
    readonly List<Setting> settings;
    public bool Always = true;  // show the window at every start
    public string Kinds = "*.iso";  // the files that "Browse..." shows, such as "*.iso;*.bin"

    public StartWindow(string title, string disc, string note, Func<string, string> wrong, params Setting[] settings) {
        this.title = title;
        this.disc = disc;
        this.note = note;
        this.wrong = wrong;
        this.settings = new List<Setting>(settings);
    }

    // The settings that the game keeps in keys.ini, before the others
    public void Add(string list) {
        int place = 0;
        Kept last = null;
        foreach (string line in list.Split(new[] {'\r', '\n'}, StringSplitOptions.RemoveEmptyEntries)) {
            string[] part = line.Split('\t');
            if (part[0] == "setting") settings.Insert(place++, last = new Kept(part[1], part[2]));
            else last.Say(part);
        }
        foreach (Setting setting in settings)
            if (setting is Kept) ((Kept)setting).Read("");
    }

    // The file keeps the options, not the number of a line, so a newer version may offer more or order them anew. What it does not know is left out.
    public void Load(string file, string keys) {
        string text = KeysFile.Read(keys);
        foreach (Setting setting in settings)
            if (setting is Kept) ((Kept)setting).Read(text);
        if (!File.Exists(file)) return;
        foreach (string line in File.ReadAllLines(file)) {
            int at = line.IndexOf('=');
            if (at < 0) continue;
            string name = line.Substring(0, at).Trim(), value = line.Substring(at + 1).Trim();
            if (name == "window") Always = value != "off";
            foreach (Setting setting in settings)
                if (setting.Name == name && !(setting is Kept)) setting.Chosen = Math.Max(0, Array.IndexOf(setting.Options, value));
        }
    }

    // Returns what could not be kept, null if all is well. The game can start either way.
    public string Save(string file, string keys) {
        var lines = new List<string> {"# What the start window of " + title + " remembers. Deleting this file brings the window and its first settings back."};
        lines.Add("window = " + (Always ? "on" : "off"));
        foreach (Setting setting in settings)
            if (!(setting is Kept)) lines.Add(setting.Name + " = " + setting.Options[setting.Chosen]);
        try {
            File.WriteAllLines(file, lines);
            string old = KeysFile.Read(keys), text = old.Length > 0 ? old : KeysFile.AppMark + "\n", first = text;
            foreach (Setting setting in settings)
                if (setting is Kept) text = ((Kept)setting).Write(text);
            if (text != first) KeysFile.Write(keys, text);
            return null;
        } catch (Exception e) {
            if (e is IOException || e is UnauthorizedAccessException) return "The settings could not be kept: " + e.Message;
            throw;
        }
    }

    // For the game's start program: the options of its own settings
    public List<string> Arguments() {
        var all = new List<string>();
        foreach (Setting setting in settings)
            if (!(setting is Kept)) all.AddRange(setting.Options[setting.Chosen].Split(new[] {' '}, StringSplitOptions.RemoveEmptyEntries));
        return all;
    }

    string Problem(string image) {
        if (image.Length == 0) return "Please choose your disc image first.";
        try {
            return File.Exists(image) ? wrong(image) : "There is no such file: " + image;
        } catch (Exception e) {
            if (e is IOException || e is UnauthorizedAccessException || e is ArgumentException || e is NotSupportedException) return e.Message;
            throw;
        }
    }

    // Returns false if the player closes the window. Only an image that fits lets the game start.
    public bool Show(ref string image) {
        string chosen = image;
        Application.EnableVisualStyles();
        using (var form = new Form()) {
            form.Text = title;
            try { form.Font = new Font(SystemFonts.MessageBoxFont.FontFamily, 9f); } catch (ArgumentException) {}  // Wine without fonts of its own
            form.AutoScaleDimensions = new SizeF(96, 96);
            form.AutoScaleMode = AutoScaleMode.Dpi;
            form.FormBorderStyle = FormBorderStyle.FixedDialog;
            form.MaximizeBox = false;
            form.StartPosition = FormStartPosition.CenterScreen;
            try { form.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (ArgumentException) {} catch (IOException) {}
            var text = new Label {Left = 14, Top = 12, Width = 532, Height = 18, UseMnemonic = false, Text = disc};
            var path = new TextBox {Left = 14, Top = 32, Width = 440, Name = "image", Text = image, AccessibleName = disc};
            var browse = new Button {Left = 462, Top = 30, Width = 84, Height = 25, Name = "browse", Text = "Browse..."};
            var state = new Label {Left = 14, Top = 60, Width = 532, Height = 34, Name = "state", UseMnemonic = false, AutoEllipsis = true, ForeColor = Color.Firebrick,
                Text = String.IsNullOrEmpty(image) ? "" : Problem(image) ?? ""};  // why an image that was good is asked for again
            form.Controls.AddRange(new Control[] {text, path, browse, state});
            int top = 98;
            var boxes = new List<ComboBox>();
            foreach (Setting setting in settings) {
                form.Controls.Add(new Label {Left = 14, Top = top + 4, Width = 130, Height = 20, UseMnemonic = false, Text = setting.Label});
                var box = new ComboBox {Left = 150, Top = top, Width = 396, DropDownStyle = ComboBoxStyle.DropDownList, Name = setting.Name, AccessibleName = setting.Label};
                box.Items.AddRange(setting.Texts);
                box.SelectedIndex = setting.Chosen;
                boxes.Add(box);
                form.Controls.Add(box);
                top += 31;
            }
            var hint = new Label {Left = 14, Top = top + 6, Width = 532, Height = 50, Name = "hint", UseMnemonic = false, Text = note};
            form.Controls.Add(hint);
            hint.Height = Math.Max(34, hint.GetPreferredSize(new Size(hint.Width, 0)).Height + 2);  // as high as its text needs
            top += hint.Height - 50;
            var always = new CheckBox {Left = 14, Top = top + 62, Width = 330, Height = 24, Name = "always", Text = "Show this window at every start", Checked = Always};
            var start = new Button {Left = 346, Top = top + 60, Width = 108, Height = 27, Name = "start", Text = "Start the game"};
            var quit = new Button {Left = 462, Top = top + 60, Width = 84, Height = 27, Name = "quit", Text = "Quit", DialogResult = DialogResult.Cancel};
            form.Controls.AddRange(new Control[] {always, start, quit});
            form.ClientSize = new Size(560, top + 100);
            path.TextChanged += (s, e) => state.Text = "";
            browse.Click += (s, e) => {
                using (var dialog = new OpenFileDialog {Title = disc, Filter = "PS2 disc image|" + Kinds}) {
                    if (dialog.ShowDialog(form) != DialogResult.OK) return;
                    path.Text = dialog.FileName;
                    state.Text = Problem(path.Text) ?? "";
                }
            };
            start.Click += (s, e) => {
                string picked = path.Text.Trim().Trim('"');
                state.Text = Problem(picked) ?? "";
                if (state.Text.Length > 0) return;
                chosen = Path.GetFullPath(picked);
                form.DialogResult = DialogResult.OK;
            };
            form.AcceptButton = start;
            form.CancelButton = quit;
            form.Shown += (s, e) => { if (path.Text.Length == 0) browse.Focus(); else start.Focus(); };
            if (form.ShowDialog() != DialogResult.OK) return false;
            for (int i = 0; i < boxes.Count; ++i) settings[i].Chosen = boxes[i].SelectedIndex;
            Always = always.Checked;
        }
        image = chosen;
        return true;
    }
}
