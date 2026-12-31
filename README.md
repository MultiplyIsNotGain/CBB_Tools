# CBB_Tools

Every CBB tool for Nuke, from one small window. Made by Mark Gordon, [couldbebetter.art](https://couldbebetter.art).

This download is tiny. It opens a window in Nuke that gets the tools you tick from their own GitHub pages, and updates them later. An update only downloads the parts that changed.

## The tools

- [CBB_Crucible](https://github.com/MultiplyIsNotGain/CBB_Crucible) checks a finished comp for technical mistakes, and its mattes.
- [CBB_LensChroma](https://github.com/MultiplyIsNotGain/CBB_LensChroma) matches the chromatic aberration in your plate.
- [CBB_Mattes](https://github.com/MultiplyIsNotGain/CBB_Mattes) builds and manages consistent DI mattes across your show. It's an early version.
- [CBB_Buddy](https://github.com/MultiplyIsNotGain/CBB_Buddy) looks after your script: precomps, tidying, clean-up and finding slow nodes. It's an early version.
- [CBB_MuzzleSmith](https://github.com/MultiplyIsNotGain/CBB_MuzzleSmith) tracks the gun in your shot and adds muzzle flashes, smoke, empty cases and interactive light. It's an early version.
- [CBB_Outline](https://github.com/MultiplyIsNotGain/CBB_Outline) makes a matte of what you type, for the whole shot. It's an early version, for Windows only, and 1.9 GB.

For Nuke 17 and above. The early versions and this installer have only been tested in Nuke Indie 17.1 on Windows.

## Install

1. Download `CBB_Tools.zip` from the [latest release](https://github.com/MultiplyIsNotGain/CBB_Tools/releases/latest) and unzip it.
2. Copy the `CBB_Tools` folder into your `.nuke` folder. You want the one with `README.txt` directly inside it. On Windows, press Windows + R and enter `%USERPROFILE%\.nuke` to find it. On Mac and Linux it is `~/.nuke`.
3. Open `init.py` in `.nuke`, or make a new text file with that name, and add these lines.

   ```python
   import nuke
   nuke.pluginAddPath('./CBB_Tools')
   ```

4. Restart Nuke. A window opens. Tick the tools you want and press **Get the ticked tools**.
5. Restart Nuke again when it says so. The tools are under CBB in the node toolbar.

Had the older CBB_Tools? Replace the whole folder with this one. A tool you installed on its own is left alone. No internet at work? Get each tool from its own page above.

## Update

Choose **CBB > Get or update CBB tools**. Your settings and files stay.

## Licence

[MIT](LICENSE). Free to use, change and share, including on commercial work. Keep the copyright notice.

CBB_Outline also brings AI models and other parts with their own terms. Meta's SAM License rules out some uses, so please [read them first](https://couldbebetter.art/#outline-licences).
