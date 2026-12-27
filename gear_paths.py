"""Every folder outside this repository that a script needs, in one place: an environment variable each, with a default (settings.sh is the same for the shell).

  GEAR_WORK        working folder for finished pictures, caches, zips and films          <repo>/work
  GEAR_EMF         tools/models of the EMF repository (make_mod.py, blender/*.py)        <repo>/../emf-enshrouded/tools/models
  GEAR_BLENDER     Blender 5.2                                                           blender (on the PATH)
  GEAR_GAME        the game's folder, the one with enshrouded.exe                        <repo>/work/game
  GEAR_GAME2       a second game folder, for tests                                       GEAR_GAME
  GEAR_EMM         EML's emm.exe, for offline checks and exports                         emm
  GEAR_STAGE       an empty folder on the game's drive for the offline checks            <repo>/work/_gear_stage
  GEAR_STUDIO      the camera tool the film scripts drive (not part of this repository)  <repo>/work/studio
  GEAR_KILN_TESTS  the console bridge kb.py of the picture scripts (not included)        <repo>/work/kiln-tests
  GEAR_DUMPS       other dumps of the game that media/cine reads                         <repo>/work/dumps

Paths must have no spaces, the shell scripts do not quote them."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")


def _of(name, default): return os.environ.get(name, default).replace("\\", "/")


WORK = _of("GEAR_WORK", ROOT + "/work")
EMF = _of("GEAR_EMF", os.path.dirname(ROOT) + "/emf-enshrouded/tools/models")
BLENDER = _of("GEAR_BLENDER", "blender")
GAME = _of("GEAR_GAME", WORK + "/game")
GAME2 = _of("GEAR_GAME2", GAME)
EMM = _of("GEAR_EMM", "emm")
STAGE = _of("GEAR_STAGE", WORK + "/_gear_stage")
STUDIO = _of("GEAR_STUDIO", WORK + "/studio")
KILN_TESTS = _of("GEAR_KILN_TESTS", WORK + "/kiln-tests")
DUMPS = _of("GEAR_DUMPS", WORK + "/dumps")
