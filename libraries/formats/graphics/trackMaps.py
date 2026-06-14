#For the race MDE7s found in Cars, NASCAR and Didji Racing: Tiki Tropics
from libraries.formats.compression.LZB import *
from libraries.helpers import LE_Integer, inMemoryFileReader
from libraries.imageHelpers import *

#To-do: rewrite this, it's a bit messy in some areas because I had to do this with no notes

def getAndDecompressData(MDE7, offset):
    MDE7.seek(offset)
    data = MDE7.read()
    if data.startswith(b'ZB'):
        decompressor = LZBDecompressor()
        data = decompressor.TSE_UnpackLzb(data)
    return data

def decodeLevelMap(levelMapData, blocks, width, height, version):
    mapReader = inMemoryFileReader(levelMapData)
    if version == 5:
        multiplier = 256
    else:
        multiplier = 512
    levelImage = imageBuilder(width*multiplier, height*multiplier)
    for y in range(height):
        for x in range(width):
            mapInfo = LE_Integer(mapReader.read(1))

            horizontalFlip = (mapInfo >> 6) & 1
            verticalFlip   = (mapInfo >> 7) & 1

            blockID = mapInfo & 0b111111
            if blockID in range(len(blocks)):
                block = blocks[blockID]

                if horizontalFlip:
                    block.horizontalFlip()
                if verticalFlip:
                    block.verticalFlip()

                levelImage.placeBlock(block.image, x*multiplier, y*multiplier)

                #Revert the flips
                if horizontalFlip:
                    block.horizontalFlip()
                if verticalFlip:
                    block.verticalFlip()

    return levelImage

def decodeChunkMap(data, blocks, version):
    mapReader = inMemoryFileReader(data)
    
    if version == 5:
        width = 8
        height = 8
        chunkSize = 128
    else:
        width = 16
        height = 16
        chunkSize = 512
    chunks=[]
    for chunk in range(len(data)//chunkSize):
        levelImage = imageBuilder(width*32, height*32)
        for y in range(height):
            for x in range(width):
                mapInfo = LE_Integer(mapReader.read(2))

                blockID = mapInfo
                if blockID in range(len(blocks)):
                    block = blocks[blockID]

                    levelImage.placeBlock(block.image, x*32, y*32)

        chunks.append(levelImage)
                
    return chunks 
    
def decodeBlockMap(data, tiles, palettes, version):
    blocks = []
    blockReader = inMemoryFileReader(data)
    
    for blockIndex in range(len(data)//16):
        blockImage = imageBuilder(32, 32)
        for y in range(4):
            for x in range(4):
                tileInfo = LE_Integer(blockReader.read(2))
                if version == 5:
                    unknown = LE_Integer(blockReader.read(2))
                paletteIndex = tileInfo >> 12

                #horizontalFlip = (tileInfo >> 10) & 1
                #verticalFlip   = (tileInfo >> 11) & 1

                tileIndex = tileInfo & 0b111111111111

                tile = decodeTile(tiles[tileIndex], palettes[paletteIndex])

                #if horizontalFlip:
                ##    tile.horizontalFlip()
                #if verticalFlip:
                #    tile.verticalFlip()

                blockImage.placeBlock(tile.image, x*8, y*8)

                #Revert the flips
                #if horizontalFlip:
                #    tile.horizontalFlip()
                #if verticalFlip:
                #    tile.verticalFlip()
        blocks.append(blockImage)
        
    return blocks



def decodeTrackFile(data, formatVersion):
    track = inMemoryFileReader(data)
    
    tiles = []
    palettes = []
    
    width = LE_Integer(track.read(4))
    height = LE_Integer(track.read(4))
    tileCount = LE_Integer(track.read(4))
    blockCount = LE_Integer(track.read(4))
    chunkCount = LE_Integer(track.read(4))
    unknown = LE_Integer(track.read(4))
    if formatVersion == 5:
        unknown = track.read(4) #Animated block count?
        
    for palette in range(16):
        colors = []
        for color in range(16):
            colors.append(decodeXBGR4444(LE_Integer(track.read(2))))
        palettes.append(colors)

    for tileIndex in range(tileCount):
        tileData = readTile(track, track.tellExact(), 0)
        track.read(32)
        tiles.append(tileData)

    

    
    if formatVersion != 5:
        blockMap = track.read(blockCount*32)
        chunkMap = track.read(chunkCount*512)
    else:
        blockMap = track.read(blockCount*64)
        chunkMap = track.read(chunkCount*128)
    levelMap = track.read((width*height)*2)
    blocks = decodeBlockMap(blockMap, tiles, palettes, formatVersion)
    chunks = decodeChunkMap(chunkMap, blocks, formatVersion)
    level  = decodeLevelMap(levelMap, chunks, width, height, formatVersion)
    #Stopping here for now, this format is *very* confusing
    return level
        
def decodeTrackMaps(data, romName, sectionIndex):
    MDE7 = inMemoryFileReader(data)
    sectionMagic = MDE7.read(4)
    sectionIdentifier = MDE7.read(4)
    trackCount = LE_Integer(MDE7.read(2))
    unknown = LE_Integer(MDE7.read(2))

    for trackIndex in range(trackCount):
        trackOffset = LE_Integer(MDE7.read(4))
        returnForNextTrack = MDE7.tell()
        levelImage = decodeTrackFile(getAndDecompressData(MDE7, trackOffset), sectionIdentifier[0])
        levelImage.save(os.getcwd()+f"/output/{romName}/maps/{sectionIndex:03}/tracks/{trackIndex:02}.png")
        #chunkIndex = 0
        #for chunk in chunks:
        #    chunk.save(os.getcwd()+f"/output/{romName}/maps/{sectionIndex:03}/tracks/{trackIndex:02}/chunks/{chunkIndex:03}.png")
        #    chunkIndex+=1
        MDE7.restore(returnForNextTrack)
        
    return
