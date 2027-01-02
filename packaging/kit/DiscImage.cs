// A quick look into a disc image before anything is downloaded or unpacked, for the start window on Windows. Part of the setup kit, beside
// StartWindow.cs, and built the same way (C# 5). It comes from the start programs of my ports (MIT, PipeKnight), which each have a copy.
//
//     string wrong = DiscImage.Wrong(path, "Some Game, Europe, SLES-00000, version 1.00", "SLES_000.00");   // null: the right disc
//     string program = DiscImage.Read(path).Program;                                                       // which of several editions it is
//
// It reads plain images (.iso) and raw ones (.bin) of the sizes that disc programs write, and SYSTEM.CNF by the same rules as the engine's own setup.
// It is no proof of a good image: the setup checks the whole one.
using System;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;

public class DiscImage {
    public string Problem;   // why this is no PlayStation 2 disc, or null
    public string Starts;    // what SYSTEM.CNF starts, as it stands there
    public string Program;   // the file's name alone, in capitals: SLES_000.00. null when it is not in the disc's first folder
    public string Version;   // VER, or null

    static readonly int[,] layouts = {{2048, 0}, {2352, 24}, {2352, 16}, {2336, 8}, {2448, 24}, {2448, 16}};  // bytes a sector, and where its data begin

    public static string Wrong(string path, string expected, params string[] programs) {
        DiscImage disc = Read(path);
        if (disc.Problem != null) return disc.Problem;
        foreach (string program in programs)
            if (disc.Program != null && String.Equals(disc.Program, program, StringComparison.OrdinalIgnoreCase)) return null;
        // Name what is there: a report with this line tells which disc it was.
        return "This disc starts " + Short(disc.Starts) + ", version " + Short(disc.Version ?? "not named") + ". Expected " + expected + ".";
    }

    static string Short(string text) { return Regex.Replace(text.Length > 60 ? text.Substring(0, 60) : text, @"[^\x20-\x7e]", "?"); }

    public static DiscImage Read(string path) {
        try {
            using (var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite)) return Look(file);
        } catch (Exception e) {
            if (e is IOException || e is UnauthorizedAccessException || e is NotSupportedException || e is ArgumentException) return No("This file cannot be read: " + e.Message);
            throw;
        }
    }

    static DiscImage No(string problem) { return new DiscImage {Problem = problem}; }

    static DiscImage Look(FileStream file) {
        var sector = new byte[2048];
        for (int i = 0; i < layouts.GetLength(0); ++i) {
            Func<long, bool> read = lba => {
                long at = lba * layouts[i, 0] + layouts[i, 1];
                if (lba < 0 || at + sector.Length > file.Length) return false;
                file.Position = at;
                int got = 0, n;
                while (got < sector.Length && (n = file.Read(sector, got, sector.Length - got)) > 0) got += n;
                return got == sector.Length;
            };
            if (!read(16) || Encoding.ASCII.GetString(sector, 0, 6) != "\x01" + "CD001") continue;
            // The root directory says where SYSTEM.CNF is. Its size need not be whole sectors.
            long root = BitConverter.ToUInt32(sector, 158), size = BitConverter.ToUInt32(sector, 166), config = -1, length = 0;
            for (long part = 0; part < Math.Min((size + 2047) / 2048, 64) && config < 0; ++part) {
                if (!read(root + part)) break;
                for (int at = 0; at + 33 < sector.Length && sector[at] > 33 && at + sector[at] <= sector.Length; at += sector[at]) {
                    string name = Encoding.ASCII.GetString(sector, at + 33, Math.Min(sector[at + 32], sector[at] - 33)).ToUpperInvariant();
                    if (name != "SYSTEM.CNF" && name != "SYSTEM.CNF;1") continue;
                    config = BitConverter.ToUInt32(sector, at + 2);
                    length = BitConverter.ToUInt32(sector, at + 10);
                    break;
                }
            }
            if (config < 0) return No("This image has no SYSTEM.CNF, so it is not a complete PlayStation 2 game disc.");
            if (!read(config)) return No("This image ends before its SYSTEM.CNF. The file is not complete.");
            return Parse(Encoding.GetEncoding(28591).GetString(sector, 0, (int)Math.Min(length, sector.Length)));
        }
        file.Position = 0;
        var start = new byte[8];
        string magic = Encoding.ASCII.GetString(start, 0, file.Read(start, 0, start.Length));
        if (magic == "MComprHD" || magic.StartsWith("CISO") || magic.StartsWith("ZISO")) return No("This image is compressed. Please unpack it to .iso first.");
        if (Path.GetExtension(file.Name).ToLowerInvariant() == ".cue") return No("This is only the list of the image's tracks. Please choose the .bin file beside it.");
        return No("This file is not a PlayStation 2 disc image (.iso, or .bin with raw sectors).");
    }

    // The value of the first line with this name: in any case, with blanks or tabs around it, up to the next blank. scripts/boot2.awk does the same.
    static string Value(string text, string name) {
        foreach (string row in text.Split('\r', '\n')) {
            Match found = Regex.Match(row, @"^(\u00ef\u00bb\u00bf)?[ \t]*" + name + @"[ \t]*=[ \t]*([^ \t\0]+)", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
            if (found.Success) return found.Groups[2].Value;
        }
        return null;
    }

    static DiscImage Parse(string text) {
        var disc = new DiscImage {Starts = Value(text, "BOOT2"), Version = Value(text, "VER")};
        if (disc.Starts == null) return No(Value(text, "BOOT") != null ? "This is a disc for the first PlayStation." : "This disc starts no PlayStation 2 program.");
        Match name = Regex.Match(disc.Starts, @"^cdrom0?:[\\/]*([^\\/;:*?]+)(;[0-9]*)?$", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
        if (name.Success) disc.Program = name.Groups[1].Value.ToUpperInvariant();
        return disc;
    }
}
