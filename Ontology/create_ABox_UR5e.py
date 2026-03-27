from owlready2 import *
import json
import os


onto = get_ontology("TBox.owl").load()
SkillModelling = onto.get_namespace("http://example.org/SkillModelling#")

SWRLB = onto.world.get_namespace("http://www.w3.org/2003/11/swrlb#")
OWL = onto.world.get_namespace("http://www.w3.org/2002/07/owl#")



with onto:
    # Add subdataproperty - TypeDescription
    class IEC61360_Definition(SkillModelling.IEC61360_IdentifyingAttribute):   domain = [SkillModelling.IEC61360_TypeDescription]; range = [str]

    # Add subdataproperty - InstanceDescription
    class IEC61360_hasShape(SkillModelling.IEC61360_Value):                    domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasContactType(SkillModelling.IEC61360_Value):              domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasDiameter(SkillModelling.IEC61360_Value):                 domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]


    class IEC61360_hasContactProcess(SkillModelling.IEC61360_Value):           domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasLength(SkillModelling.IEC61360_Value):                   domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasWidth(SkillModelling.IEC61360_Value):                    domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasHeight(SkillModelling.IEC61360_Value):                   domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasDepth(SkillModelling.IEC61360_Value):                   domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasPosition(SkillModelling.IEC61360_Value):                 domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]

    class IEC61360_hasNutLength(SkillModelling.IEC61360_Value):                domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasThreadDiameter(SkillModelling.IEC61360_Value):           domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    
    class IEC61360_hasTeethNumber(SkillModelling.IEC61360_Value):              domain = [SkillModelling.IEC61360_InstanceDescription]; range = [int]
    class IEC61360_hasPressureAngle(SkillModelling.IEC61360_Value):            domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasPitchCircleDiameter(SkillModelling.IEC61360_Value):      domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasModule(SkillModelling.IEC61360_Value):                   domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]

    class IEC61360_hasGraspLength(SkillModelling.IEC61360_Value):              domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasGraspHeight(SkillModelling.IEC61360_Value):              domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasGraspShape(SkillModelling.IEC61360_Value):               domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    
    class IEC61360_hasStrokeMin(SkillModelling.IEC61360_Value):                domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasStrokeMax(SkillModelling.IEC61360_Value):                domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasGraspMaterial(SkillModelling.IEC61360_Value):            domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasGraspSurface(SkillModelling.IEC61360_Value):             domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasGraspProcess(SkillModelling.IEC61360_Value):             domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]

    class IEC61360_hasInsideLength(SkillModelling.IEC61360_Value):             domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasInsideWidth(SkillModelling.IEC61360_Value):              domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasInsideHeight(SkillModelling.IEC61360_Value):             domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]

    class IEC61360_hasOverallLength(SkillModelling.IEC61360_Value):            domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasOverallWidth(SkillModelling.IEC61360_Value):             domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasOverallHeight(SkillModelling.IEC61360_Value):            domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]

    class IEC61360_hasNeighbor(SkillModelling.IEC61360_Value):                 domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasDirection(SkillModelling.IEC61360_Value):                domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]
    class IEC61360_hasEstimatedTime(SkillModelling.IEC61360_Value):            domain = [SkillModelling.IEC61360_InstanceDescription]; range = [float]
    class IEC61360_hasLocateIn(SkillModelling.IEC61360_Value):                 domain = [SkillModelling.IEC61360_InstanceDescription]; range = [str]

    

    

    # ======== Product ========
    # open json file
    with open("ABoxInput/ABox_Product_UR5e.json", "r") as f:
        ProductData = json.load(f)

    # create Product
    for ProductInstance in ProductData["ProductList"]:

        # create Product
        CSS_Product = SkillModelling.CSS_Product(str(ProductInstance["ProductName"]))
        CSS_Product.comment.append(ProductInstance["Comment"])

        # create Property
        for PropertyInstance in ProductInstance["hasProperty"]:
            CSS_Property = SkillModelling.CSS_Property(str(ProductInstance["ProductName"]) + "_" + str(PropertyInstance))
            CSS_Product.CSS_hasProperty.append(CSS_Property)

            # Create DataElement
            IEC61360_DataElement = SkillModelling.IEC61360_DataElement(str(ProductInstance["ProductName"]) + "_" + str(PropertyInstance) + "_DataElement")
            CSS_Property.IEC61360_hasDataElement.append(IEC61360_DataElement)
            
            # Create TypeDescription
            IEC61360_TypeDescription = SkillModelling.IEC61360_TypeDescription(str(ProductInstance["ProductName"]) + "_" + str(PropertyInstance) + "_Definition")
            IEC61360_DataElement.IEC61360_hasTypeDescription.append(IEC61360_TypeDescription)

            # Create InstanceDescription
            IEC61360_InstanceDescription = SkillModelling.IEC61360_InstanceDescription(str(ProductInstance["ProductName"]) + "_" + str(PropertyInstance) + "_Values")
            IEC61360_DataElement.IEC61360_hasInstanceDescription.append(IEC61360_InstanceDescription)
            IEC61360_InstanceDescription.IEC61360_instanceHasType.append(IEC61360_TypeDescription)
            
            # Create Definition and Values
            for key, value in ProductInstance["hasProperty"][PropertyInstance].items():
                if key == "Definition":
                    IEC61360_TypeDescription.IEC61360_Definition.append(ProductInstance["hasProperty"][PropertyInstance]["Definition"])
                # Map key to the correct data property if it exists
                elif hasattr(IEC61360_InstanceDescription, f"IEC61360_has{key}"):
                    if key in ["Shape", "ContactType", "GraspShape", "GraspSurface", "GraspMaterial", "ContactProcess", "Position", "GraspProcess"]:
                        getattr(IEC61360_InstanceDescription, f"IEC61360_has{key}").append(str(value))
                    elif key == "TeethNumber":
                        getattr(IEC61360_InstanceDescription, f"IEC61360_has{key}").append(int(value))
                    else:
                        getattr(IEC61360_InstanceDescription, f"IEC61360_has{key}").append(float(value))


    # ======== Robot and Actuator ========
    # AutonomousRobot
    with open("ABoxInput/ABox_Resource_UR5e.json", "r") as f:
        ResourceData = json.load(f)

    for RobotInstance in ResourceData["AutonomousRobotList"]:
        # create AutonomousRobot
        AuR_AutonomousRobot = SkillModelling.AuR_AutonomousRobot(str(RobotInstance["AutonomousRobotName"]))
        AuR_AutonomousRobot.comment.append(str(RobotInstance["Comment"]))

        # create Actuator
        for ActuatorInstance in RobotInstance["consistsOf_Actuator"]:
            AuR_Actuator = SkillModelling.AuR_Actuator(str(ActuatorInstance))
            AuR_AutonomousRobot.AuR_consistsOfActuator.append(AuR_Actuator)

            # create Capability, CapabilityConstraint, Property
            for key, value in RobotInstance["provides_Capability"].items():
                # create Capability
                CSS_Capability = SkillModelling.CSS_Capability(str(key))
                AuR_AutonomousRobot.CSS_providesCapability.append(CSS_Capability)

                # create CapabilityConstraint, Property
                for key, value in value.items():
                    if key == "ConstrainedBy_CapabilityConstraint":
                        CSS_CapabilityConstraint = SkillModelling.CSS_CapabilityConstraint(str(value))
                        CSS_Capability.CSS_isRestrictedBy.append(CSS_CapabilityConstraint)
                    elif key == "references_Property":
                        for key, value in value.items():
                            CSS_Property = SkillModelling.CSS_Property(str(key))
                            CSS_Capability.CSS_CapabilityIsSpecifiedBy.append(CSS_Property)
                            # DataElement
                            IEC61360_DataElement = SkillModelling.IEC61360_DataElement(str(key) + "_DataElement")
                            CSS_Property.IEC61360_hasDataElement.append(IEC61360_DataElement)
                            # TypeDescription
                            IEC61360_TypeDescription = SkillModelling.IEC61360_TypeDescription(str(key) + "_Definition")
                            IEC61360_DataElement.IEC61360_hasTypeDescription.append(IEC61360_TypeDescription)
                            # InstanceDescription
                            IEC61360_InstanceDescription = SkillModelling.IEC61360_InstanceDescription(str(key) + "_Values")
                            IEC61360_DataElement.IEC61360_hasInstanceDescription.append(IEC61360_InstanceDescription)
                            IEC61360_InstanceDescription.IEC61360_instanceHasType.append(IEC61360_TypeDescription)

                            for key, value in value.items():
                                if key == "Definition":
                                    IEC61360_TypeDescription.IEC61360_Definition.append(str(value))
                                elif key == "StrokeMin" or key == "StrokeMax" or key == "GraspHeight":
                                    getattr(IEC61360_InstanceDescription, f"IEC61360_has{key}").append(float(value))
                                else:
                                    getattr(IEC61360_InstanceDescription, f"IEC61360_has{key}").append(str(value))
   
    # ======== Skill ========
    with open("ABoxInput/ABox_Skill_UR5e.json", "r") as f:
        SkillData = json.load(f)
    
    for SkillInstance in SkillData["SkillList"]:
        CSS_TechnicalResource = SkillModelling.CSS_TechnicalResource("UR5e")
        # Create Skill
        TSP_Skill = SkillModelling.TSP_Skill(str(SkillInstance["SkillName"]))
        CSS_TechnicalResource.CSS_providesSkill.append(TSP_Skill)
        TSP_Skill.comment.append(str(SkillInstance["restrictedBy_Capability"]))
        
        # Create Capability
        Capability_name = "Capability" + str(SkillInstance["SkillName"])     
        CSS_Capability = SkillModelling.CSS_Capability(Capability_name)
        CSS_Capability.comment.append(str(SkillInstance["restrictedBy_Capability"]))
        CSS_Capability.CSS_isRealizedBySkill.append(TSP_Skill)

        # Create SkillParameter and AtomicSkill
        for parameter in SkillInstance["hasSkillParameter"]:
            TSP_SkillParameter = SkillModelling.TSP_SkillParameter(str(parameter))
            TSP_Skill.TSP_hasParameter.append(TSP_SkillParameter)
        if "consistsOf_AtomicSkill" in SkillInstance:
            for AtomicSkill in SkillInstance["consistsOf_AtomicSkill"]:
                TSP_Primitive = SkillModelling.TSP_Primitive(str(AtomicSkill))
                TSP_Skill.TSP_consistsOfPrimitive.append(TSP_Primitive)
            
            

onto.save("ABox_UR5e.owl", format="rdfxml")
print("ABox saved.")