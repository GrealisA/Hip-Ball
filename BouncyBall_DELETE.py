import maya.cmds as cmds

ballAnimLayerName = "BouncingBall"
ballGroupName = "BouncingBallGroup"

def getAnimLayer(layerName):
	ballAnimLayer = cmds.ls(layerName,type="animLayer")
	return ballAnimLayer

def getBallGroup(groupName):
	ballGroup = cmds.ls(groupName,type="transform")

	return ballGroup

def deleteBalls():
	ballGroup = getBallGroup(ballGroupName)
	ballAnimLayer = getAnimLayer(ballAnimLayerName)
	cmds.delete(ballGroup)
	cmds.delete(ballAnimLayer)

deleteBalls()