# CBB_Tools

Every CBB tool for Nuke in one folder, with one install. Made by Mark Gordon, [couldbebetter.art](https://couldbebetter.art).

## What's in it

- [CBB_Crucible](https://github.com/MultiplyIsNotGain/CBB_Crucible) v1.5 checks a finished comp for technical mistakes, and its mattes.
- [CBB_LensChroma](https://github.com/MultiplyIsNotGain/CBB_LensChroma) v4.1 matches the chromatic aberration in your plate.
- [CBB_Mattes](https://github.com/MultiplyIsNotGain/CBB_Mattes) v0.11.2 builds and manages consistent DI mattes across your show. It's an early version.
- [CBB_Buddy](https://github.com/MultiplyIsNotGain/CBB_Buddy) v0.1.1 looks after your script: precomps, tidying, clean-up and finding slow nodes. It's an early version.

For Nuke 17 and above. CBB_Mattes and CBB_Buddy have only been tested in Nuke Indie 17.1 on Windows.

## Install

1. Download `CBB_Tools.zip` from the [latest release](https://github.com/MultiplyIsNotGain/CBB_Tools/releases/latest) and unzip it.
2. Copy the `CBB_Tools` folder into your `.nuke` folder. You want the one with `README.txt` directly inside it. On Windows, press Windows + R and enter `%USERPROFILE%\.nuke` to find it. On Mac and Linux it is `~/.nuke`.
3. Open `init.py` in `.nuke`, or make a new text file with that name, and add these lines.

   ```python
   import nuke
   nuke.pluginAddPath('./CBB_Tools')
   ```

4. Restart Nuke. The tools are under CBB in the node toolbar.

If you already have one of the tools, take its folder and its line in `init.py` out first.

## Licence

[MIT](LICENSE). Free to use, change and share, including on commercial work. Keep the copyright notice.
