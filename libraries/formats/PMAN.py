#packfile.dat from the Torus Games N-Gage titles
from libraries.helpers import LE_Integer

def PMAN(package):
    with open(package, "rb") as packfile:
        signature = packfile.read(4)
        if signature != b'PMAN': #This is likely the other packfile format
            return None

        sectionData = []
        
        fileCount       = LE_Integer(packfile.read(4))
        copyrightString = packfile.read(0x28)
        padding         = packfile.read(0x10)
        
        #From this point forward, the format is identical to DPAK

        for entry in range(fileCount):
            sectionType   = packfile.read(4) #Always 0 here
            sectionOffset = LE_Integer(packfile.read(4))
            sectionSize   = LE_Integer(packfile.read(4))
            sectionFlags  = packfile.read(4) #Always 0 here

            returnOffset = packfile.tell()

            packfile.seek(sectionOffset)
            data = packfile.read(sectionSize)

            sectionData.append(data)
            packfile.seek(returnOffset)

    return sectionData
