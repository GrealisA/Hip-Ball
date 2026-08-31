#Instructions for use:

#Select worldspace object(s) to be tracked
#Execute


import maya.cmds as cmds

ballAnimLayerName = "BouncingBall"
ballGroupName = "BouncingBallGroup"
start_frame = cmds.playbackOptions(q=True, minTime=True)
end_frame = cmds.playbackOptions(q=True,maxTime=True)
rotation_orders = ['xyz', 'yzx', 'zxy', 'xzy', 'yxz', 'zyx']

#create animation layer if doesnt already exsit
def getAnimLayer(layerName, createIfNotFound = False):
	ballAnimLayer = cmds.ls(layerName,type="animLayer")
	if ballAnimLayer == [] and createIfNotFound:
		cmds.animLayer(layerName, lock=True)
		ballAnimLayer = cmds.ls(layerName,type="animLayer")
	return ballAnimLayer


#create group if doenst already exist
def getBallGroup(groupName, objects = [], overwrite = False):
	ballGroup = cmds.ls(groupName,type="transform")

	if overwrite and objects != []:
		if ballGroup != []:
			groupObjects = cmds.ls(ballGroup, dag=1, type=['mesh','nurbsSurface'])

			for grpObj in groupObjects:
				objects.append(grpObj)

			if len(groupObjects) > 0:
				cmds.ungroup(ballGroup, world=True )
			else:
				cmds.delete(ballGroup)
		if len(objects) > 0:
			ballGroup = cmds.group(objects, n=groupName)
		else:
			print("No Objects to be grouped")
	return ballGroup


#create ball with size of control
def createBall(objName, objRadius):
	ball = cmds.polySphere(radius=objRadius, name=objName)
	#apply texture
	return ball


def getBallName(obj):
	objPath = cmds.ls(obj)[0].split(":")
	return str(objPath[0]) + ":" +str(objPath[-1]) + "_ball"


def getObjRadius(obj):

	childShapes = cmds.listRelatives(obj, children=True, type="shape")
	if childShapes != []:
		objShape = childShapes[0]
		sizeMaxX = cmds.getAttr(objShape + '.boundingBoxMaxX')
		sizeMaxY = cmds.getAttr(objShape + '.boundingBoxMaxY')
		sizeMaxZ = cmds.getAttr(objShape + '.boundingBoxMaxZ')

		maxValue = max([sizeMaxX, sizeMaxY, sizeMaxZ])
		return maxValue/20

	return 10



def checkBallInAnimLayer(obj, animationLayer):
	ballAnimLayerAttributes = cmds.animLayer(animationLayer, query=True, at=True)
	if ballAnimLayerAttributes:
		for attribute in ballAnimLayerAttributes:
			if attribute.split(".")[0] == obj[0]:
				return True
	return False


def addObjToAnimLayer(obj, AnimationLayer, baseAnimationLayer):
	cmds.setKeyframe(obj, animLayer=baseAnimationLayer, t=start_frame)

	selectBall(obj)

	cmds.animLayer(AnimationLayer, edit = True, addSelectedObjects = True)
	cmds.setKeyframe(obj, animLayer=AnimationLayer, t=start_frame)


def selectBall(ballObj):
	cmds.select(clear=True)
	cmds.select(ballObj)


def setKeyframeAllValues(obj, attribute, frame, animationLayer, values = []):
	attrPath = obj + '.' + attribute
	cmds.setKeyframe(attrPath + 'X', value=values[0], time=frame, animLayer=animationLayer)
	cmds.setKeyframe(attrPath + 'Y', value=values[1], time=frame, animLayer=animationLayer)
	cmds.setKeyframe(attrPath + 'Z', value=values[2], time=frame, animLayer=animationLayer)

def setWorldSpaceBaseLocation(obj, ballObj, baseAnimLayer):
	#objWLocation = [0,0,0]
	#objWRotation = [0,0,0]
	objWScale = [1,1,1]
	objWScale = [i * getObjRadius(obj) for i in objWScale]
	objROO = cmds.xform(obj,q=True,roo=True)

	setAnimLayerLockState(baseAnimLayer, False)
	cmds.setAttr(ballObj[0]+'.rotateOrder', rotation_orders.index(objROO))
	#setKeyframeAllValues(ballObj[0], 'translate', start_frame, baseAnimLayer, objWLocation)
	#setKeyframeAllValues(ballObj[0], 'rotate', start_frame, baseAnimLayer, objWRotation)
	setKeyframeAllValues(ballObj[0], 'scale', start_frame, baseAnimLayer, objWScale)
	setAnimLayerLockState(baseAnimLayer, True)


def getAttName(fullname):
	parts = fullname.split('.')
	return parts[-1]

def copyKeyframesToBall(obj, ballObj):

	animAttributes = cmds.listAnimatable(obj);
	for attribute in animAttributes:
		numKeyframes = cmds.keyframe(attribute, query=True, keyframeCount=True)
		if (numKeyframes > 0):
			cmds.copyKey(attribute)
			cmds.selectKey(clear=1)
			cmds.selectKey(ballObj, time=(start_frame,))

			attrPath = ballObj[0] + '.' + getAttName(attribute)

			try:
				cmds.pasteKey(attrPath, option='replaceCompletely')
			except:
				print("Couldn't paste keys for attribute:" + attrPath)


def bakeWorldSpaceToBall(obj, ballObj, ballAnimLayer):
	bakeList = []
	
	parents = cmds.listRelatives(obj,parent=True)
	if parents != None:
		#duplicate object 
		duplicateObj = cmds.duplicate(obj,name='ball_temp_anim',rc=True,rr=True)
		
		#delete duplicated children
		children = cmds.listRelatives(duplicateObj,c=True,pa=True)[1:]
		for c in children:
			cmds.delete(c)
		
		#unparent object,add constraints and append it to bake list
		toBake = cmds.parent(duplicateObj,w=True)
		bakeList.append(toBake)
		cmds.parentConstraint(obj,toBake,mo=False)
		cmds.scaleConstraint(obj,toBake,mo=False)
	
	# bake animations
	for i in bakeList:
		cmds.bakeResults(i, t=(start_frame,end_frame), dl=ballAnimLayer)
		#apply animation to ball
		copyKeyframesToBall(duplicateObj, ballObj)
		#delete baked object
		cmds.delete(i)



def setAnimLayerLockState(AnimLayer, lockState):
	allAnimLayers = cmds.ls(type='animLayer')
	if AnimLayer not in allAnimLayers:
		print('"{0}" is not a valid animation layer'.format(AnimLayer))
		return

	# Lock or unlock the animation layer
	cmds.animLayer(AnimLayer, edit=True, lock=lockState)

	# Now lock or unlock all animation curves in the specified layer
	baseLayer = cmds.animLayer(q=True, root=True)
	if AnimLayer == baseLayer:
		allAnimCurves = set(cmds.ls(type='animCurve'))
		for animLayerName in allAnimLayers:
			if animLayerName == baseLayer:
				continue
			layerCurves = cmds.animLayer(animLayerName, q=True, animCurves=True) or []
			allAnimCurves -= set(layerCurves)
		for animCurve in allAnimCurves:
			try:
				cmds.setAttr(animCurve+'.ktv', lock=lockState)
			except:
				1

	else:
		layerAnimCurves = cmds.animLayer(AnimLayer, q=True, animCurves=True) or []
		for animCurve in layerAnimCurves:
			try:
				cmds.setAttr(animCurve+'.ktv', lock=lockState)
			except:
				1

def BouncyBall():
	#get selected objects
	selected = cmds.ls(sl=True,long=True)

	if selected == []:
		cmds.error("No Object Selected")

	cmds.currentTime(start_frame)

	ballAnimLayer = getAnimLayer(ballAnimLayerName, True)[0]
	baseAnimationLayer = cmds.ls(cmds.animLayer([ballAnimLayer], query=True, root=True), type="animLayer")[0]
	lockedAnimLayers, allAnimLayers = getLockedAnimLayers()

	balls = cmds.ls(ballGroupName, dag=1, type=['mesh','nurbsSurface'])

	for selectObj in selected:
		ballName = getBallName(selectObj)
		ballObj = cmds.ls(ballName, long=False)

		#Delete any prior ball
		if ballObj != []:
			for ball in ballObj:
				cmds.delete(ball)
		
		#Create ball and add it to animation layer
		ballObj = createBall(ballName, 10)

		if len(ballObj) > 0:
			#append ball to balls
			balls.append(ballObj[0])


		if not checkBallInAnimLayer(ballObj, ballAnimLayer):
			batchSetLockLayers([baseAnimationLayer,ballAnimLayer], False, lockedAnimLayers)
			#add ball to animation layer
			addObjToAnimLayer(ballObj, ballAnimLayer, baseAnimationLayer)
			batchSetLockLayers([baseAnimationLayer,ballAnimLayer], True, lockedAnimLayers)
		
		setWorldSpaceBaseLocation(selectObj, ballObj, baseAnimationLayer)
		
		batchSetLockLayers([ballAnimLayer], False, lockedAnimLayers)
		bakeWorldSpaceToBall(selectObj, ballObj, ballAnimLayer)
		batchSetLockLayers([ballAnimLayer], True, lockedAnimLayers)
		
		cmds.currentTime(start_frame+1)
		cmds.currentTime(start_frame)

	#group balls
	getBallGroup(ballGroupName, balls, True)

	cmds.select(clear=True)
	cmds.select(selected)

def getLockedAnimLayers():
	allAnimLayers = cmds.ls(type="animLayer")
	lockedAnimLayers = []

	for aLayer in allAnimLayers:
		if cmds.animLayer(aLayer, q=1,lock=1):
			lockedAnimLayers.append(aLayer)

	return lockedAnimLayers, allAnimLayers

def batchSetLockLayers(layers = [], lock = False, lockedLayers = []):
	for aLayer in layers:
		if lockedLayers != [] and aLayer in lockedLayers:
			setAnimLayerLockState(aLayer, lock)
		elif lockedLayers == []:
			setAnimLayerLockState(aLayer, lock)

def getOriginalObject(ballObj):
	if ballObj[len(ballObj)-5:len(ballObj)] == "_ball":
		ballObj = ballObj[:-5]

	splitBall = ballObj.split(':')
	objNamespace = splitBall[0]
	objName = splitBall[1]
	obj = cmds.ls(objNamespace+'::'+objName)
	return obj

def recalculateAll():
	selected = cmds.ls(sl=True,long=True)
	cmds.currentTime(start_frame)

	cmds.delete(getAnimLayer(ballAnimLayerName))
	ballAnimLayer = getAnimLayer(ballAnimLayerName, True)[0]
	baseAnimationLayer = cmds.ls(cmds.animLayer([ballAnimLayer], query=True, root=True), type="animLayer")[0]

	lockedAnimLayers, allAnimLayers = getLockedAnimLayers()
	batchSetLockLayers(allAnimLayers, False, lockedAnimLayers)
	setAnimLayerLockState(baseAnimationLayer, True)


	balls = cmds.ls(ballGroupName, dag=1, type=['mesh','nurbsSurface'])

	for ballObj in balls:
		if ballObj[len(ballObj)-5:len(ballObj)] == "Shape":
			ballObj = ballObj[:-5]

		originalObject = getOriginalObject(ballObj)

		if originalObject != []:
			obj = originalObject[0]
			ball = [ballObj]
			
			if not checkBallInAnimLayer(ballObj, ballAnimLayer):
				addObjToAnimLayer(ball, ballAnimLayer, baseAnimationLayer)
			
			bakeWorldSpaceToBall(obj, ball, ballAnimLayer)
			
			cmds.currentTime(start_frame+1)
			cmds.currentTime(start_frame)
		else:
			cmds.warning("Cannot find " + ballObj[:-5])

	cmds.select(clear=True)
	cmds.select(selected)

	for aLayer in lockedAnimLayers:
		setAnimLayerLockState(aLayer, True)

#delete bouncyballs
def deleteBalls():
	ballGroup = getBallGroup(ballGroupName)
	ballAnimLayer = getAnimLayer(ballAnimLayerName)
	cmds.delete(ballGroup)
	cmds.delete(ballAnimLayer)

#deleteBalls()
BouncyBall()
#recalculateAll()

"""TO DO
future:
	give ball texture
"""
