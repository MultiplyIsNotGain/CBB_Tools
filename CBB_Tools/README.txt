CBB TOOLS
Every CBB tool for Nuke, from one small window. Made by Mark Gordon, couldbebetter.art

INSTALL
1. Open your .nuke folder. On Windows, press Windows + R and enter %USERPROFILE%\.nuke
   On Mac and Linux it is ~/.nuke
2. Copy the CBB_Tools folder into it. You want the one with this README directly inside it.
3. Open init.py in .nuke, or make a new text file with that name. Add these lines:

   import nuke
   nuke.pluginAddPath('./CBB_Tools')

4. Restart Nuke. A window opens. Tick the tools you want and press Get the ticked tools.
5. Restart Nuke again when it says so. The tools are under CBB in the node toolbar.

THE TOOLS
CBB_Crucible      checks a finished comp for technical mistakes
CBB_LensChroma    matches the chromatic aberration in your plate
CBB_Mattes        builds and manages consistent DI mattes across your show
CBB_Buddy         looks after your script: precomps, tidying, clean-up, slow nodes
CBB_MuzzleSmith   tracks the gun in your shot and adds muzzle flashes that follow it
CBB_Outline       type what you want a matte of, and get one for the whole shot (Windows only, 1.9 GB)

UPDATE
Choose CBB > Get or update CBB tools. Tools with a newer version are ticked for you. Only the parts that changed are downloaded.
Your settings and files stay. If you changed one of a tool's own files and the update changes it too, yours goes in the "kept" folder.

GOOD TO KNOW
It only goes online when the window opens or you press its button. It asks github.com for the tools and sends nothing about you or your shots.
Already have a tool on its own? It's left alone. To have it looked after here, take its folder and its line in init.py out first.
Had the older CBB_Tools? Replace the whole folder with this one.
No internet, or it's blocked at work? Get each tool from couldbebetter.art and install it on its own.

LICENCES
The CBB tools are free under the MIT licence, commercial work included.
CBB_Outline also brings AI models and other parts with their own terms, in CBB_Outline/licences. SAM 3's rules out some uses, so read them first.
