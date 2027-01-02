// The Windows entry point. Everything that is the same in all my ports is in packaging/kit: the start window, the choice of the folder, the check of
// the disc image, the build tools and the start of tools/desktop.py. Here are this game's names and settings. The commit in packaging/kit/COMMIT has
// a page about it, docs/start-program.md.
using System;
using System.Reflection;

[assembly: AssemblyTitle("Wangan Midnight Recomp")]
[assembly: AssemblyProduct("Wangan Midnight Recomp")]
[assembly: AssemblyDescription("Builds and starts Wangan Midnight from your own PlayStation 2 disc")]
[assembly: AssemblyCompany("PipeKnight")]
[assembly: AssemblyCopyright("Copyright (c) 2026-2027 PipeKnight, MIT licence")]
[assembly: AssemblyVersion("@NUMBER@.0")]
[assembly: AssemblyFileVersion("@NUMBER@.0")]
[assembly: AssemblyInformationalVersion("@VERSION@")]

class Launcher {
    // Lines of keys.ini that the F1 menu writes too (host/display_settings.hpp and host/keymap.cpp of the patched runtime)
    const string Shared =
        "setting\tpicture_format\tPicture format\n" +
        "default\t4:3\n" +
        "choice\t4:3\t4:3, as the game shows it\n" +
        "choice\t16:9\t16:9, stretched\n" +
        "choice\twide\tWide race camera: more road, nothing stretched\n" +
        "setting\tscale\tResolution\n" +
        "unset\tThe game's own choice\n" +
        "choice\t1\t1x, as on the PS2: the fastest\n" +
        "choice\t2\t2x\n" +
        "choice\t3\t3x\n" +
        "choice\t4\t4x, for strong graphics cards\n" +
        "setting\tvsync\tVSync\n" +
        "unset\tAutomatic\n" +
        "choice\ton\tOn: no tearing\n" +
        "choice\toff\tOff: less delay, but the picture may tear\n" +
        "setting\tless_lag\tInput lag\n" +
        "default\toff\n" +
        "choice\toff\tUsual: the steadiest speed\n" +
        "choice\ton\tLess, can cost speed on slow PCs\n";

    [STAThread]
    static int Main(string[] command) {
        // Space: 1.25 GB for the build tools, 0.3 GB for the compiled game, and 0.6 GB for a plain copy of a raw image (.bin)
        return new StartProgram("Wangan Midnight Recomp", "WanganMidnightRecomp", "WANGAN_MIDNIGHT", "WanganMidnight.ps2", 3L << 30, 2304L << 20,
                                "Wangan Midnight, Japan, SLPS-20185, version 1.02", "SLPS_201.85") {
            Kinds = "*.iso;*.bin",
            List = Shared,
            Own = new[] {  // these are options of tools/desktop.py
                new StartWindow.Setting("display", "Display", "Window", "Full screen|--fullscreen"),
                new StartWindow.Setting("controls", "Controls", "Controller or keyboard", "Controller with the triggers as pedals|--controls racing-triggers",
                                        "Steering wheel, not tried in this game|--controls wheel")},
            Note = "In the game, F1 or Select and Start together opens the menu with these and more settings, the keys and the quick saves. F11 switches full screen on and off.",
            Places = new[] {@"Quick saves, CD|CD\states"},  // an image of the original CD has its own
            Help = new[] {
                "[--jobs N] [--cpu auto|avx2|sse4.1|sse2] [--frames N] [--no-card]",
                "[--controls classic|racing-triggers|wheel]",
                "[--original-aspect | --widescreen | --wide-camera] [--remember-picture]",
                "[--fullscreen] [--size WIDTHxHEIGHT] [--scale auto|1|2|3|4|low-spec] [--vsync on|off]",
                "[--api auto|dx12|vulkan|software] [--presentation standard|sdl]"}
        }.Run(command);
    }
}
