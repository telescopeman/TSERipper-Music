#DPAK is the container format used by most Torus GBA/Leapster/Didj games
from libraries.helpers import LE_Integer, findData

def DPAK(rom):
    wasFound, DPAKStart = findData(rom, b'DPAK')
    
    if wasFound:
        with open(rom, "rb") as cart:
            sectionData = []
            cart.seek(DPAKStart+4)
            entries = LE_Integer(cart.read(2))
            signature = cart.read(10)
            for entry in range(entries):
                sectionType   = LE_Integer(cart.read(4))
                sectionOffset = LE_Integer(cart.read(4))
                sectionSize   = LE_Integer(cart.read(4))
                sectionFlags  = LE_Integer(cart.read(4)) #Always 0, never used

                returnOffset = cart.tell()

                cart.seek(sectionOffset+DPAKStart)
                data = cart.read(sectionSize)
                
                sectionData.append(data)
                cart.seek(returnOffset)
                
        return sectionData
    return None
