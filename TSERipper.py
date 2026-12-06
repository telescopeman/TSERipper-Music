#Torus Games GBA music ripping tool
from libraries.helpers import *
from libraries.formats.DPAK import *
from libraries.formats.PMAN import *
from libraries.formats.audio.MUSC import *

#Set the current working directory
#(because Python defaults to System32 now when scripts are ran directly for some reason)
scriptPath = os.path.dirname(os.path.abspath(__file__))
os.chdir(scriptPath)

files = dialog("files").paths

for file in files:
    romName = os.path.basename(file).split(".")[0]
    index = 0
    if ".dat" in file.lower(): #packfile.dat or PACKFILE.DAT
        sectionData = PMAN(file)
        if sectionData:
            if not os.path.exists(os.getcwd()+f"/output/{romName}/sections/"):
                os.makedirs(os.getcwd()+f"/output/{romName}/sections/")
            for section in sectionData:
                with open(os.getcwd()+f"/output/{romName}/sections/{index:02}.bin", "w+b") as sectionFile:
                    sectionFile.write(section)
                index+=1
                
    if ".gba" in file.lower() or ".bin" in file.lower():
        sectionData = DPAK(file)
        if sectionData:
            if not os.path.exists(os.getcwd()+f"/output/{romName}/sections/"):
                os.makedirs(os.getcwd()+f"/output/{romName}/sections/")
            for section in sectionData:
                with open(os.getcwd()+f"/output/{romName}/sections/{index:02}.bin", "w+b") as sectionFile:
                    sectionFile.write(section)
                if section.startswith(b'MUSC'): #Music and sound effects
                    convertMUSC(section, romName)
    
    


