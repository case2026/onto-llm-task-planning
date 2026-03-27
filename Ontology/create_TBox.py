from owlready2 import *

onto = get_ontology("http://example.org/SkillModelling#")


with onto:
    # ---------- IEC_ 61360 ----------
    class IEC61360_DataElement(Thing): pass
    class IEC61360_TypeDescription(Thing): pass
    class IEC61360_InstanceDescription(Thing): pass 

    # ---------- SUMO / DUL stubs ----------
    class SUMO_Attribute(Thing): pass
    class SUMO_Object(Thing): pass
    class SUMO_Device(SUMO_Object): pass
    class SUMO_Process(Thing): pass
    class DUL_Quality(Thing): pass

    # ---------- CSS core ----------
    class CSS_Property(SUMO_Attribute): pass
    class CSS_ServiceProvider(Thing): pass
    class CSS_ServiceRequester(Thing): pass
    class CSS_ServiceOffer(Thing): pass
    class CSS_Service(Thing): pass

    class CSS_Capability(Thing): pass
    class CSS_CapabilityConstraint(Thing): pass
    class CSS_CapabilitySequence(Thing): pass

    class CSS_Precondition(CSS_CapabilityConstraint): pass
    class CSS_Postcondition(CSS_CapabilityConstraint): pass
    class CSS_Invariant(CSS_CapabilityConstraint): pass

    class CSS_Product(SUMO_Object): pass
    class CSS_TechnicalProcess(SUMO_Process): pass
    class CSS_TechnicalResource(SUMO_Object): pass

    class CSS_Skill(Thing): pass
    class CSS_AtomicSkill(CSS_Skill): pass
    class CSS_CompoundSkill(CSS_Skill): pass
    class CSS_SkillSequence(Thing): pass
    class CSS_SkillParameter(Thing): pass
    class CSS_SkillInterface(Thing): pass

    # ---------- TSP ----------
    class TSP_Task(Thing): pass
    class TSP_Skill(Thing): pass
    class TSP_Primitive(Thing): pass
    class TSP_SkillParameter(Thing): pass
    class TSP_Precondition(Thing): pass
    class TSP_Postcondition(Thing): pass

    # ---------- ISA-88 ----------
    class ISA88_StateMachine(Thing): pass
    class ISA88_State(Thing): pass
    class ISA88_Transition(Thing): pass
    class ISA88_StateCommand(Thing): pass

    # ---------- OSI + Protocols ----------
    class OPCUA_SkillInterface(CSS_SkillInterface): pass
    class OPCUA_Object(Thing): pass
    class OPCUA_Method(Thing): pass

    class MQTT_SkillInterface(CSS_SkillInterface): pass
    class MQTT_Client(Thing): pass
    class MQTT_Topic(Thing): pass

    class ROS_SkillInterface(CSS_SkillInterface): pass
    class ROS_Client(Thing): pass
    class ROS_Topic(Thing): pass

    # ---------- VDI2206 ----------
    class VDI2206_MechatronicSystem(Thing): pass
    class VDI2206_Module(Thing): pass
    class VDI2206_Component(Thing): pass
    class VDI2206_Actuator(VDI2206_Component): pass
    class VDI2206_Sensor(VDI2206_Component): pass

    # ---------- CORAX / CORA ----------
    class CORAX_Motion(SUMO_Process): pass
    class CORAX_RobotMotion(CORAX_Motion): pass
    class CORAX_Region(SUMO_Object): pass
    class CORAX_PhysicalEnvironment(SUMO_Object): pass
    class CORA_Robot(SUMO_Device, CSS_TechnicalResource, VDI2206_MechatronicSystem): pass

    # ---------- AUR ----------
    class AuR_AutonomousRobot(CORA_Robot): pass
    class AuR_Actuator(Thing): pass
    class AuR_Sensor(Thing): pass
    class AuR_Plan(Thing): pass
    class AuR_Control(Thing): pass
    class AuR_ProcessingElement(Thing): pass
    class AuR_CommunicationElement(Thing): pass
    class AuR_Estimation(Thing): pass


    # ---------- POS ----------
    class POS_CoordinateSystem(Thing): pass
    class POS_GlobalCoordinateSystem(POS_CoordinateSystem): pass
    class POS_LocalCoordinateSystem(POS_CoordinateSystem): pass
    class POS_PositionCoordinateSystem(POS_CoordinateSystem): pass
    class POS_OrientationCoordinateSystem(POS_CoordinateSystem): pass

    class POS_PositionMeasure(Thing): pass
    class POS_OrientationMeasure(Thing): pass
    class POS_PoseMeasure(Thing): pass
    class POS_QuantitativePose(POS_PoseMeasure): pass

    class POS_PositionPoint(POS_PositionMeasure): pass
    class POS_PositionRegion(POS_PositionMeasure): pass
    class POS_OrientationValue(POS_OrientationMeasure): pass
    class POS_OrientationRegion(POS_OrientationMeasure): pass

    class POS_PositionTransformationFunction(Thing): pass
    class POS_QuantPoseTransformationFunction(Thing): pass
    class POS_OrientationTransformationFunction(Thing): pass

    # one-way equivalence (avoid fragile base reset loops)
    SUMO_Attribute.equivalent_to.append(DUL_Quality)

    OPCUA_SkillInterface.equivalent_to.append(OPCUA_Object)
    MQTT_SkillInterface.equivalent_to.append(MQTT_Client)
    ROS_SkillInterface.equivalent_to.append(ROS_Client)

    AuR_Actuator.equivalent_to.append(VDI2206_Actuator)
    AuR_Sensor.equivalent_to.append(VDI2206_Sensor)

    CSS_SkillSequence.equivalent_to.append(TSP_Task)
    CSS_CompoundSkill.equivalent_to.append(TSP_Skill)
    CSS_AtomicSkill.equivalent_to.append(TSP_Primitive)

    CSS_SkillParameter.equivalent_to.append(TSP_SkillParameter)

    # ====================================
    # OBJECT PROPERTIES WITH CARDINALITIES
    # ===================================

    # CSS — services & references
    class CSS_matches(ObjectProperty, SymmetricProperty, IrreflexiveProperty):                      domain = [CSS_Property]; range = [CSS_Property]; 
    class CSS_hasProperty(ObjectProperty):                          domain = [CSS_Product]; range = [CSS_Property];
    class CSS_references(ObjectProperty):                           domain = [CSS_CapabilityConstraint]; range = [CSS_Property]
    class CSS_CapabilityIsRestrictedBy(ObjectProperty):             domain = [CSS_Capability]; range = [CSS_CapabilityConstraint]
    class CSS_CapabilityIsSpecifiedBy(ObjectProperty):              domain = [CSS_Capability]; range = [CSS_Property]
    class CSS_ServiceIsSpecifiedBy(ObjectProperty):                 domain = [CSS_Service]; range = [CSS_Property]
    
    class CSS_proposes(ObjectProperty):                             domain = [CSS_ServiceProvider]; range = [CSS_ServiceOffer]; 
    class CSS_receives(ObjectProperty):                             domain = [CSS_ServiceRequester]; range = [CSS_ServiceOffer]; 
    class CSS_demands(ObjectProperty):                              domain = [CSS_ServiceRequester]; range = [CSS_Service]
    class CSS_offersUseOf(ObjectProperty):                          domain = [CSS_Service]; range = [CSS_Capability]
    class CSS_offers(ObjectProperty):                               domain = [CSS_ServiceProvider]; range = [CSS_Service]
    class CSS_requiresProduct(ObjectProperty):                      domain = [CSS_ServiceRequester]; range = [CSS_Product]
    class CSS_assures(ObjectProperty):                              domain = [CSS_Service]; range = [CSS_Product]
    class CSS_isInputFor(ObjectProperty):                           domain = [CSS_Service]; range = [CSS_ServiceOffer]


    # CSS — process & product
    class CSS_hasInput(ObjectProperty):                             domain = [CSS_TechnicalProcess]; range = [CSS_Product]
    class CSS_isInputFor(ObjectProperty):                           domain = [CSS_Product]; range = [CSS_TechnicalProcess]; inverse_object_property = CSS_hasInput
    class CSS_hasOutput(ObjectProperty):                            domain = [CSS_TechnicalProcess]; range = [CSS_Product]
    class CSS_isOutputFor(ObjectProperty):                          domain = [CSS_Product]; range = [CSS_TechnicalProcess]; inverse_object_property = CSS_hasOutput
    class CSS_precedes(ObjectProperty):                             domain = [CSS_TechnicalProcess]; range = [CSS_TechnicalProcess]
    class CSS_requiresCapabilityConstraint(ObjectProperty):         domain = [CSS_TechnicalProcess]; range = [CSS_CapabilityConstraint]


    # CSS — skill & resource
    class CSS_controls(ObjectProperty):                             domain = [CSS_Skill]; range = [CSS_TechnicalProcess]
    class CSS_isControlledBy(ObjectProperty):                       domain = [CSS_TechnicalProcess]; range = [CSS_Skill]; inverse_object_property = CSS_controls
    class CSS_isRealizedBySkillParameter(ObjectProperty):           domain = [CSS_Property]; range = [CSS_SkillParameter]
    class CSS_isRealizedBySkill(ObjectProperty):                    domain = [CSS_Capability]; range = [CSS_Skill]

    class CSS_providesSkill(ObjectProperty):                        domain = [CSS_TechnicalResource]; range = [CSS_Skill]
    class CSS_providesCapability(ObjectProperty):                   domain = [CSS_TechnicalResource]; range = [CSS_Capability]
    class CSS_isRestrictedBy(ObjectProperty):                       domain = [CSS_Capability]; range = [CSS_CapabilityConstraint]

    class CSS_hasSkillParameter(ObjectProperty):                    domain = [CSS_Skill]; range = [CSS_SkillParameter]
    class CSS_hasPrecondition(ObjectProperty):                      domain = [CSS_Skill]; range = [CSS_Precondition]
    class CSS_hasPostcondition(ObjectProperty):                     domain = [CSS_Skill]; range = [CSS_Postcondition]
    class CSS_accessedThrough(ObjectProperty):                      domain = [CSS_Skill]; range = [CSS_SkillInterface]
    class CSS_exposesStateMachine(ObjectProperty):                  domain = [CSS_SkillInterface]; range = [ISA88_StateMachine]
    class CSS_exposesSkillParameter(ObjectProperty):                domain = [CSS_SkillInterface]; range = [CSS_SkillParameter]
    class CSS_consistsOfCompoundSkill(ObjectProperty):              domain = [CSS_SkillSequence]; range = [CSS_CompoundSkill]
    class CSS_consistsOfAtomicSkill(ObjectProperty):                domain = [CSS_CompoundSkill]; range = [CSS_AtomicSkill]
    class CSS_consistsOfCapability(ObjectProperty):                 domain = [CSS_CapabilitySequence]; range = [CSS_Capability]
    class CSS_accessibleThrough(ObjectProperty):                    domain = [CSS_Skill]; range = [CSS_SkillInterface]
    class CSS_SkillBehaviorConformsTo(ObjectProperty):              domain = [CSS_Skill]; range = [ISA88_StateMachine]
    class CSS_TechnicalResourceBehaviorConformsTo(ObjectProperty):  domain = [CSS_TechnicalResource]; range = [ISA88_StateMachine]


    # ISA-88
    class ISA88_hasState(ObjectProperty):                           domain = [ISA88_StateMachine]; range = [ISA88_State]
    class ISA88_hasTransition(ObjectProperty):                      domain = [ISA88_StateMachine]; range = [ISA88_Transition]
    class ISA88_hasIncomingTransition(ObjectProperty):              domain = [ISA88_State]; range = [ISA88_Transition]
    class ISA88_hasOutgoingTransition(ObjectProperty):              domain = [ISA88_State]; range = [ISA88_Transition]
    class ISA88_hasSourceState(ObjectProperty):                     domain = [ISA88_Transition]; range = [ISA88_State]
    class ISA88_hasTargetState(ObjectProperty):                     domain = [ISA88_Transition]; range = [ISA88_State]
    class ISA88_triggers(ObjectProperty):                           domain = [ISA88_StateCommand]; range = [ISA88_Transition]
    

    class OPCUA_organizes(ObjectProperty):                          domain = [OPCUA_Object]; range = [OPCUA_Method]
    class MQTT_subscribesTo(ObjectProperty):                        domain = [MQTT_Client]; range = [MQTT_Topic]
    class ROS_subscribesTo(ObjectProperty):                         domain = [ROS_Client]; range = [ROS_Topic]
    class ISA88_inokedByOPCUAMethod(ObjectProperty):                domain = [ISA88_Transition]; range = [OPCUA_Method]
    class ISA88_inokedByMQTTTopic(ObjectProperty):                  domain = [ISA88_Transition]; range = [MQTT_Topic]
    class ISA88_inokedByROSTopic(ObjectProperty):                   domain = [ISA88_Transition]; range = [ROS_Topic]

    # TSP
    class TSP_hasPostcondition(ObjectProperty):                     domain = [TSP_Skill]; range = [TSP_Postcondition]
    class TSP_hasPrecondition(ObjectProperty):                      domain = [TSP_Skill]; range = [TSP_Precondition]
    class TSP_hasParameter(ObjectProperty):                         domain = [TSP_Skill]; range = [TSP_SkillParameter]
    class TSP_consistsOfSkill(ObjectProperty):                      domain = [TSP_Task]; range = [TSP_Skill]
    class TSP_consistsOfPrimitive(ObjectProperty):                  domain = [TSP_Skill]; range = [TSP_Primitive]
    
    # CORAX / POS
    class CORA_robotPart(ObjectProperty):                           domain = [SUMO_Device]; range = [CORA_Robot]
    class CORA_agentRobot(ObjectProperty):                          domain = [CORA_Robot]; range = [SUMO_Process]
    class CORAX_part(ObjectProperty):                               domain = [CORAX_Region]; range = [CORAX_PhysicalEnvironment]

    class POS_pose(ObjectProperty):                                 domain = [SUMO_Object]; range = [POS_PoseMeasure]
    class POS_inPCS(ObjectProperty):                                domain = [POS_PositionPoint]; range = [POS_PositionCoordinateSystem]
    class POS_inOPS(ObjectProperty):                                domain = [POS_OrientationValue]; range = [POS_OrientationCoordinateSystem]
    class POS_orientedAt(ObjectProperty):                           domain = [SUMO_Object]; range = [POS_OrientationMeasure]
    class POS_positionedAt(ObjectProperty):                         domain = [SUMO_Object]; range = [POS_PositionMeasure]
    class POS_refPCS(ObjectProperty):                               domain = [POS_CoordinateSystem]; range = [SUMO_Object]
    class POS_refOCS(ObjectProperty):                               domain = [POS_OrientationCoordinateSystem]; range = [SUMO_Object]
    
    class POS_posePosition(ObjectProperty):                         domain = [POS_PoseMeasure]; range = [POS_PositionMeasure]
    class POS_poseOrientation(ObjectProperty):                      domain = [POS_PoseMeasure]; range = [POS_OrientationMeasure]
    class POS_mapsPCSOutput(ObjectProperty):                        domain = [POS_PositionTransformationFunction]; range = [POS_PositionPoint]
    class POS_maspPCSInput(ObjectProperty):                         domain = [POS_PositionTransformationFunction]; range = [POS_PositionPoint]
    class POS_mapsOPSOutput(ObjectProperty):                        domain = [POS_OrientationTransformationFunction]; range = [POS_OrientationValue]
    class POS_mapsOCSOutput(ObjectProperty):                        domain = [POS_QuantPoseTransformationFunction]; range = [POS_OrientationValue]
    class POS_hasOutput(ObjectProperty):                            domain = [POS_QuantPoseTransformationFunction]; range = [POS_QuantitativePose]
    class POS_hasInput(ObjectProperty):                             domain = [POS_QuantPoseTransformationFunction]; range = [POS_QuantitativePose]
    
    # VDI2206 / AuR
    class VDI2206_consistsOfMechatronicSystem(ObjectProperty):      domain = [VDI2206_MechatronicSystem]; range = [VDI2206_MechatronicSystem]
    class VDI2206_consistsOfModule(ObjectProperty):                 domain = [VDI2206_MechatronicSystem]; range = [VDI2206_Module]
    class VDI2206_consistsOfComponent(ObjectProperty):              domain = [VDI2206_Module]; range = [VDI2206_Component]
    class AuR_consistsOfPlan(ObjectProperty):                       domain = [AuR_AutonomousRobot]; range = [AuR_Plan]
    class AuR_consistsOfControl(ObjectProperty):                    domain = [AuR_AutonomousRobot]; range = [AuR_Control]
    class AuR_consistsOfEstimation(ObjectProperty):                 domain = [AuR_AutonomousRobot]; range = [AuR_Estimation]
    class AuR_consistsOfProcessingElement(ObjectProperty):          domain = [AuR_AutonomousRobot]; range = [AuR_ProcessingElement]
    class AuR_consistsOfCommunicationElement(ObjectProperty):       domain = [AuR_AutonomousRobot]; range = [AuR_CommunicationElement]
    class AuR_consistsOfSensor(ObjectProperty):                     domain = [AuR_AutonomousRobot]; range = [AuR_Sensor]
    class AuR_consistsOfActuator(ObjectProperty):                   domain = [AuR_AutonomousRobot]; range = [AuR_Actuator]


    # IEC61360
    class IEC61360_hasDataElement(ObjectProperty):                  domain = [CSS_Property]; range = [IEC61360_DataElement]
    class IEC61360_hasTypeDescription(ObjectProperty):              domain = [IEC61360_DataElement]; range = [IEC61360_TypeDescription]
    class IEC61360_hasInstanceDescription(ObjectProperty):          domain = [IEC61360_DataElement]; range = [IEC61360_InstanceDescription]
    class IEC61360_instanceHasType(ObjectProperty):                 domain = [IEC61360_InstanceDescription]; range = [IEC61360_TypeDescription]
    

    # =========================
    # Cardinalities
    # =========================

    # CSS
    # CSS_Product.is_a.append(CSS_hasProperty.min(1, CSS_Property))
    # CSS_CapabilityConstraint.is_a.append(CSS_references.min(1, CSS_Property))
    # CSS_ServiceRequester.is_a.append(CSS_demands.min(1, CSS_Service))
    # CSS_Service.is_a.append(CSS_offersUseOf.min(1, CSS_Capability))
    # CSS_ServiceProvider.is_a.append(CSS_offers.min(1, CSS_Service))
    # CSS_ServiceRequester.is_a.append(CSS_requires.min(1, CSS_Product))
    # CSS_Service.is_a.append(CSS_assures.min(1, CSS_Product))

    # CSS_TechnicalProcess.is_a.append(CSS_hasInput.min(1, CSS_Product))
    # CSS_Product.is_a.append(CSS_isInputFor.exactly(1, CSS_TechnicalProcess))
    # CSS_TechnicalProcess.is_a.append(CSS_hasOutput.min(1, CSS_Product))
    # CSS_Product.is_a.append(CSS_isOutputFor.exactly(1, CSS_TechnicalProcess))
    # CSS_TechnicalProcess.is_a.append(CSS_requires.min(1, CSS_CapabilityConstraint))

    # CSS_Skill.is_a.append(CSS_controls.min(1, CSS_TechnicalProcess))
    # CSS_TechnicalProcess.is_a.append(CSS_isControlledBy.min(1, CSS_Skill))
    # CSS_SkillInterface.is_a.append(CSS_exposes.exactly(1, ISA88_StateMachine))
    # CSS_SkillSequence.is_a.append(CSS_consistsOf.min(1, CSS_Skill))
    # CSS_CapabilitySequence.is_a.append(CSS_consistsOf.min(1, CSS_Capability))
    # CSS_CompoundSkill.is_a.append(CSS_consistsOf.min(1, CSS_Skill))
    # CSS_Skill.is_a.append(CSS_accessibleThrough.min(1, CSS_SkillInterface))
    # CSS_Skill.is_a.append(CSS_behaviorConformsTo.exactly(1, ISA88_StateMachine))
    # CSS_TechnicalResource.is_a.append(CSS_behaviorConformsTo.max(1, ISA88_StateMachine))

    # # ISA-88
    # ISA88_StateMachine.is_a.append(ISA88_hasState.min(1, ISA88_State))
    # ISA88_StateMachine.is_a.append(ISA88_hasTransition.min(1, ISA88_Transition))
    # ISA88_State.is_a.append(ISA88_hasIncomingTransition.min(1, ISA88_Transition))
    # ISA88_State.is_a.append(ISA88_hasOutgoingTransition.min(1, ISA88_Transition))
    # ISA88_Transition.is_a.append(ISA88_hasSourceState.min(1, ISA88_State))
    # ISA88_Transition.is_a.append(ISA88_hasTargetState.min(1, ISA88_State))
    # ISA88_Transition.is_a.append(ISA88_triggers.exactly(1, ISA88_StateCommand))

    # # TSP
    # TSP_Skill.is_a.append(TSP_hasPostcondition.min(1, TSP_Postcondition))
    # TSP_Skill.is_a.append(TSP_hasPrecondition.min(1, TSP_Precondition))
    # TSP_Task.is_a.append(TSP_consistsOf.min(1, TSP_Skill))

    # # CORAX / POS
    # CORAX_Region.is_a.append(CORAX_part.min(1, CORAX_PhysicalEnvironment))
    # SUMO_Object.is_a.append(POS_pose.min(1, POS_PoseMeasure))
    # POS_PositionPoint.is_a.append(POS_inPCS.exactly(1, POS_PositionCoordinateSystem))
    # POS_OrientationValue.is_a.append(POS_inOPS.exactly(1, POS_OrientationCoordinateSystem))
    # SUMO_Object.is_a.append(POS_orientedAt.min(1, POS_OrientationMeasure))
    # SUMO_Object.is_a.append(POS_positionedAt.min(1, POS_PositionMeasure))
    # POS_CoordinateSystem.is_a.append(POS_refPCS.exactly(1, SUMO_Object))
    # POS_OrientationCoordinateSystem.is_a.append(POS_refOCS.exactly(1, SUMO_Object))

    # # # POS
    # POS_PoseMeasure.is_a.append(POS_posePosition.min(1, POS_PositionMeasure))
    # POS_PoseMeasure.is_a.append(POS_poseOrientation.min(1, POS_OrientationMeasure))
    # POS_PositionTransformationFunction.is_a.append(POS_mapsPCSOutput.exactly(1, POS_PositionPoint))
    # POS_PositionTransformationFunction.is_a.append(POS_maspPCSInput.exactly(1, POS_PositionPoint))
    # POS_OrientationTransformationFunction.is_a.append(POS_mapsOPSOutput.exactly(1, POS_OrientationValue))
    # POS_QuantPoseTransformationFunction.is_a.append(POS_mapsOCSOutput.exactly(1, POS_OrientationValue))
    # POS_QuantPoseTransformationFunction.is_a.append(POS_hasOutput.exactly(1, POS_QuantitativePose))
    # POS_QuantPoseTransformationFunction.is_a.append(POS_hasInput.exactly(1, POS_QuantitativePose))

    # # # VDI2206 / AuR
    # VDI2206_MechatronicSystem.is_a.append(VDI2206_consistsOf.min(1, VDI2206_Module))
    # VDI2206_Module.is_a.append(VDI2206_consistsOf.min(1, VDI2206_Component))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_Plan))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_Control))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_Estimation))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_ProcessingElement))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_CommunicationElement))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_Sensor))
    # AuR_AutonomousRobot.is_a.append(AuR_consistsOf.min(1, AuR_Actuator))

    # # # IEC61360
    # IEC61360_DataElement.is_a.append(IEC61360_hasTypeDescription.min(1, IEC61360_TypeDescription))
    # IEC61360_DataElement.is_a.append(IEC61360_hasInstanceDescription.min(1, IEC61360_InstanceDescription))
    # IEC61360_DataElement.is_a.append(IEC61360_hasInstanceDescription.max(3, IEC61360_InstanceDescription))
    # IEC61360_InstanceDescription.is_a.append(IEC61360_instanceHasType.exactly(1, IEC61360_TypeDescription))


    # =========================
    # DATA / ANNOTATION
    # =========================
    class IEC61360_IdentifyingAttribute(DataProperty):      domain = [IEC61360_TypeDescription]; range = [str]
    class IEC61360_RelationalAttribute(DataProperty):       domain = [IEC61360_TypeDescription]; range = [str]
    class IEC61360_SemanticAttribute(DataProperty):         domain = [IEC61360_TypeDescription]; range = [str]
    class IEC61360_ValueRelatedAttribute(DataProperty):     domain = [IEC61360_TypeDescription]; range = [str]

    class IEC61360_Value(DataProperty):                     domain = [IEC61360_InstanceDescription]; 
    class IEC61360_Quality(DataProperty):                   domain = [IEC61360_InstanceDescription]; range = [str]
    class IEC61360_ExpressionGoal(DataProperty):            domain = [IEC61360_InstanceDescription]; range = [OneOf(['ActualValue', 'Requirement', 'Assurance'])]
    class IEC61360_InterpretationLogic(DataProperty):       domain = [IEC61360_InstanceDescription]; range = [OneOf(['LessThan', 'LessThanOrEqual', 'Equal', 'NotEqual', 'GreaterThan', 'GreaterThanOrEqual'])]

    # ---------- Annotation ----------
    CSS_TechnicalProcess.comment.append("Production-relevant activity at any level of granularity that might affect materials and is performed by resources.")
    CSS_TechnicalResource.comment.append("Entity capable of performing functions specified as capabilities and potentially implemented as skills.")
    CSS_Product.comment.append("Physical object being used as an input or created as an output of a production process.")
    CSS_Skill.comment.append("Executable implementation of an encapsulated (automation) function specified by a capability.")
    CSS_SkillSequence.comment.append("A sequence of skills.")
    CSS_CompoundSkill.comment.append("An executable implementation of a capability that is composed of more than two simple skills.")
    CSS_AtomicSkill.comment.append("An executable implementation of a capability that is realized directly by atomic actions, without decomposition into further skills.")
    CSS_SkillInterface.comment.append("Access point to configure, control, and monitor a skill.")
    CSS_SkillParameter.comment.append("Data unit to configure, control, and monitor the execution of a skill.")
    CSS_Service.comment.append("Description of the commercial aspects and means of provision of offered capabilities.")
    CSS_ServiceRequester.comment.append("Demands services under particular commercial aspects by providing either a specification of services or a specification of product requirements.")
    CSS_ServiceProvider.comment.append("Provides services and can propose offers to ServiceRequesters.")
    CSS_ServiceOffer.comment.append("Proposal for a binding contract from the Service Provider to execute one or more particular services that a ServiceRequester can receive and accept.")
    CSS_Capability.comment.append("Implementation-independent specification of a function in industrial production to achieve an effect in the physical or virtual world.")
    CSS_CapabilityConstraint.comment.append("Condition imposed on a capability that further details its applicability.")
    CSS_CapabilitySequence.comment.append("A sequence of capabilities.")
    CSS_Property.comment.append("Quality or characteristic inherent in or ascribed to any CSS model element.")
    CSS_Precondition.comment.append("A condition that must hold before a function can be executed.")
    CSS_Postcondition.comment.append("A condition that must hold after a function has been executed.")
    CSS_Invariant.comment.append("A condition that must hold during the execution of a function.")

    SUMO_Device.comment.append("An artifact whose purpose is to serve as an instrument in a specific subclass of a process.")
    SUMO_Object.comment.append("Corresponds roughly to the class of ordinary objects.")
    SUMO_Process.comment.append("The class of things that happen and have temporal parts or stages.")
    SUMO_Attribute.comment.append("Qualities that cannot or are chosen not to reify into subclasses of.")
    
    CORAX_Region.comment.append("A topographic location, encompassing surfaces of objects, imaginary places, and geographic areas.")
    CORAX_PhysicalEnvironment.comment.append("An object that has at least one specific part: a region in which it is located.")
    CORAX_Motion.comment.append("A agent's process of movement.")
    CORAX_RobotMotion.comment.append("Any process of movement where the agent is a robot and the patient is one of its (robot) parts.")
    CORA_Robot.comment.append("An agentive device purposed to act in the physical world to accomplish tasks.")

    POS_CoordinateSystem.comment.append("An abstract entity used for specifiying location and orientation that is defined in relation to a single reference object.")
    POS_GlobalCoordinateSystem.comment.append("An arbitrary coordinate system chosen by an agent as the global reference frame that constitutes the global coordinate system for that agent")
    POS_LocalCoordinateSystem.comment.append("A coordinate system bounded to a hierarchical structure of coordinate system and that is not at the root of the structure.")
    POS_PoseMeasure.comment.append("A quantity comprising orientation and position.")
    POS_QuantitativePose.comment.append("A PoseMeasure having an OrientationValue and a PositionPoint.")
    POS_QuantPoseTransformationFunction.comment.append("Transformations between quantitative poses.")
    POS_PositionMeasure.comment.append("A measure attributed to a (physical) object describing its position.")
    POS_PositionPoint.comment.append("The quantitative position of an object in a coordinate system projected on the physical space.")
    POS_PositionRegion.comment.append("A qualitative region in a position coordinate system.")
    POS_PositionCoordinateSystem.comment.append("An abstract entity used for specifying location in relation to a reference object.")
    POS_PositionTransformationFunction.comment.append("A function that maps position points into other position points (possibly in another coordinate system).")
    POS_OrientationMeasure.comment.append("A measure attributed to the orientation of a (physical) object.")
    POS_OrientationRegion.comment.append("An abstract region used to represent the qualitative orientation in an OrientationCoordinateSystem.")
    POS_OrientationValue.comment.append("The quantitative orientation of a given object in an orientation coordinate system.")
    POS_OrientationCoordinateSystem.comment.append("An abstract entity used for specifying orientation in relation to a reference object.")
    POS_OrientationTransformationFunction.comment.append("A function that maps OrientationValue to OrientationValue (possibly in another OrientationCoordinateSystem).")

    DUL_Quality.comment.append("A perceivable or measurable particular that inheres in an endurant (object) or perdurant (event/process).")

    VDI2206_MechatronicSystem.comment.append("Integration of mechanical, electric/electronic systems, and associated information processing.")
    VDI2206_Module.comment.append("A collection of components grouped to fulfill a broader function within the mechatronic system.")
    VDI2206_Component.comment.append("The smallest replaceable or maintainable parts of the mechatronic system.")
    VDI2206_Sensor.comment.append("Component for detecting and providing information about the current properties of the basic system and about the environment.")
    VDI2206_Actuator.comment.append("Component used for the targeted influencing of state variables in mechatronic systems.")
 
    AuR_AutonomousRobot.comment.append("A robot that can sense its environment, plan based on that environment, and act upon that environment with the intent of reaching some task-specific goal without external control.")
    AuR_Actuator.comment.append("An entity that makes some change.")
    AuR_CommunicationElement.comment.append("An entity that passes information between the sender and the recipient.")
    AuR_Control.comment.append("Respond to the input in order to reach some desired output.")
    AuR_Estimation.comment.append("A process to infer the state, based on sensor information, previous knowledge, and some algorithm.")
    AuR_Plan.comment.append("A proposed arrangement in advance that considers a list of intended steps/actions associated with timing and resources for doing or achieving a goal in the future.")
    AuR_ProcessingElement.comment.append("A computational element with processing capability upon which software artifacts may be deployed for execution.")
    AuR_Sensor.comment.append("An entity that measures some property of a phenomenon that may be altered/changed by some stimulus to produce, in general, a quantity.")

    OPCUA_SkillInterface.comment.append("A technology-agnostic interface compliant to OPC UA standard to interact with skills.")
    OPCUA_Object.comment.append("Node that represents a physical or abstract element of a system.")
    OPCUA_Method.comment.append("Callable software function that is a component of an Object.")

    MQTT_SkillInterface.comment.append("A technology-agnostic interface compliant to MQTT standard to interact with skills.")
    MQTT_Client.comment.append("A program or device that uses MQTT to listen for certain topics that can be reached via the broker.")
    MQTT_Topic.comment.append("A hierarchical, UTF‑8 encoded string that serves as the addressing mechanism within the MQTT publish/subscribe protocol.")

    ROS_SkillInterface.comment.append("A technology-agnostic interface compliant to ROS standard to interact with skills.")
    ROS_Client.comment.append("A node that initiates a request to another node (the service) using the ROS request–reply service mechanism.")
    ROS_Topic.comment.append("Named buses over which nodes exchange messages.")

    TSP_Task.comment.append("A fully instantiated sequence of skills, with specified parameters, characterized as solving a specific goal in the environment.")
    TSP_Skill.comment.append("High-level building blocks used to compose a robot program or task.")
    TSP_Primitive.comment.append("A single action performed in relation to the robot system.")
    TSP_SkillParameter.comment.append("The objects that are relevant for the skill.")
    TSP_Precondition.comment.append("Conditions that must be satisfied before a robot skill is executed.")
    TSP_Postcondition.comment.append("Predictions of the outcomes after a robot skill has been executed.")
    
    ISA88_StateMachine.comment.append("A model describing the states of a machine and their transitions.")
    ISA88_State.comment.append("The current condition of a machine expressed as an ordered procedure or programming routine.")
    ISA88_Transition.comment.append("A passage from one state to another.")
    ISA88_StateCommand.comment.append("A procedural element that in effect cause a state transition to occur.")

    IEC61360_DataElement.comment.append("A formal description of properties that characterize a technical system, consisting of a type description and (optionally) an instance description.")
    IEC61360_TypeDescription.comment.append("Representation of the characteristics of a physical or logical object that can be used to describe this object.")
    IEC61360_InstanceDescription.comment.append("Expression of certain values of a property.")
    IEC61360_IdentifyingAttribute.comment.append("A collection of attributes that identify an information object.")
    IEC61360_RelationalAttribute.comment.append("A collection of attributes that specify the relationships of an information object to other information objects or classes.")
    IEC61360_SemanticAttribute.comment.append("A collection of attributes that specify the meaning of an information object.")
    IEC61360_ValueRelatedAttribute.comment.append("A collection of attributes that specify the value(s) and unit(s) of an information object.")
    IEC61360_ExpressionGoal.comment.append("The purpose that a data element expresses, whether a requirement, an assurance, an actual value, or a variable.")
    IEC61360_InterpretationLogic.comment.append("A logical interpretation of the value.")
    IEC61360_Value.comment.append("A measurable value of the instance.")
    IEC61360_Quality.comment.append("Indicates the quality of the value, in means of quality of measure.")

# Save ontology
onto.save(file="TBox.owl", format="rdfxml")
print("Ontolgy saved.")
