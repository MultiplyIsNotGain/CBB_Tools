CBB TOOLS
Every CBB tool for Nuke in one folder. Made by Mark Gordon, couldbebetter.art

WHAT'S IN IT
CBB_Crucible            checks a finished comp for technical mistakes
CBB_LensChroma          matches the chromatic aberration in your plate
CBB_Mattes              builds and manages consistent DI mattes across your show
CBB_Mattes_Supervisor   where a supervisor keeps a show's matte list
CBB_Buddy               looks after your script: precomps, tidying, clean-up, slow nodes

Each folder has its own README. For how they work, see couldbebetter.art

INSTALL
1. Open your .nuke folder. On Windows, press Windows + R and enter %USERPROFILE%\.nuke
   On Mac and Linux it is ~/.nuke
2. Copy the CBB_Tools folder into it. You want the one with this README directly inside it.
3. Open init.py in .nuke, or make a new text file with that name. Add these lines:

   import nuke
   nuke.pluginAddPath('./CBB_Tools')

4. Restart Nuke. The tools are under CBB in the node toolbar.

ALREADY HAVE ONE OF THEM?
Take its folder and its line in init.py out first, so Nuke uses the copy in here.

UPDATE
Replace the whole CBB_Tools folder with the new one and restart Nuke.

Free under the MIT licence, commercial work included.
