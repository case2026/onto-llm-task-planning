from owlready2 import *
# owlready2.reasoning.JAVA_MEMORY = "6000000" 


onto = get_ontology("ABox_MyJoghurt.owl").load()
SkillModelling = onto.get_namespace("http://example.org/SkillModelling#")
# SWRLB = onto.get_namespace("http://www.w3.org/2003/11/swrlb#")
rdfs = onto.get_namespace("http://www.w3.org/2000/01/rdf-schema#")

with onto:
    neighbor_with_neighbor_rule = Imp()
    neighbor_with_neighbor_rule.set_as_rule(
        "CSS_Property(?NeighborProperty1), CSS_Property(?NeighborProperty2), "
        "IEC61360_hasDataElement(?NeighborProperty1, ?Neighbor1DE), IEC61360_hasDataElement(?NeighborProperty2, ?Neighbor2DE), "
        "IEC61360_hasInstanceDescription(?Neighbor1DE, ?Neighbor1ID), IEC61360_hasInstanceDescription(?Neighbor2DE, ?Neighbor2ID), "

        "IEC61360_hasNeighbor(?Neighbor1ID, ?N1), IEC61360_hasNeighbor(?Neighbor2ID, ?N2), "
        "equal(?N1, ?N2), "
        "differentFrom(?NeighborProperty1, ?NeighborProperty2) "
        "-> CSS_matches(?NeighborProperty1, ?NeighborProperty2)"
    )

    # Gripper_with_Object
    Gripper_with_Object_rule = Imp()
    Gripper_with_Object_rule.set_as_rule(
        "AuR_AutonomousRobot(?AuR_AutonomousRobot), CSS_Product(?product), "
        "CSS_providesCapability(?AuR_AutonomousRobot, ?Capability), CSS_CapabilityIsSpecifiedBy(?Capability, ?grippergraspinterface), CSS_hasProperty(?product, ?productgraspinterface), "
        "IEC61360_hasDataElement(?grippergraspinterface, ?gripperDE), IEC61360_hasDataElement(?productgraspinterface, ?productDE), "
        "IEC61360_hasInstanceDescription(?gripperDE, ?gripperID), IEC61360_hasInstanceDescription(?productDE, ?productID), "
        "IEC61360_hasGraspShape(?gripperID, ?gripperShape), IEC61360_hasStrokeMin(?gripperID, ?gripperSMin), IEC61360_hasStrokeMax(?gripperID, ?gripperSMax), IEC61360_hasGraspHeight(?gripperID, ?gripperH), IEC61360_hasGraspSurface(?gripperID, ?gripperS), IEC61360_hasGraspMaterial(?gripperID, ?gripperM), "
        "IEC61360_hasGraspShape(?productID, ?productShape), IEC61360_hasGraspLength(?productID, ?productL), IEC61360_hasGraspHeight(?productID, ?productH), IEC61360_hasGraspSurface(?productID, ?productS), IEC61360_hasGraspMaterial(?productID, ?productM), "
        "equal(?gripperShape, ?productShape), equal(?gripperS, ?productS), equal(?gripperM, ?productM), "
        "lessThanOrEqual(?gripperSMin, ?productL), lessThanOrEqual(?productL, ?gripperSMax), "
        "lessThanOrEqual(?productH, ?gripperH), "
        "-> CSS_matches(?grippergraspinterface, ?productgraspinterface)"
    )


    AllDifferent(onto.CSS_Property.instances())
    AllDifferent(onto.CSS_Product.instances())
    AllDifferent(onto.AuR_AutonomousRobot.instances())
    AllDifferent(onto.CSS_Capability.instances())
    sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True)   # debug=2

    print("############################################################")
    print("CSS_Property:-----------------------------------------------------------------")
    print("############################################################")
    for p in onto.CSS_Property.instances():
        print(p.name, "→", [q.name for q in p.CSS_matches])
    for p in neighbor_with_neighbor_rule.CSS_matches:
        print(p.name, "→", [q.name for q in p.CSS_matches])


    time_start = time.time()
    process_myjoghurt = onto.world.as_rdflib_graph()
    q_process_myjoghurt = """
        PREFIX : <http://example.org/SkillModelling#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        INSERT {
        ?process a :CSS_TechnicalProcess ;
                :CSS_requiresCapabilityConstraint ?capabilityconstraint ;
                rdfs:comment ?label .
        }
        WHERE {
        # Take all capabilities that some technical resource provides
        ?technicalresource :CSS_providesCapability ?capability .
        ?capability :CSS_isRestrictedBy ?capabilityconstraint .

        # Create a new technical process requiring the same capability
        BIND(STRAFTER(STR(?capability), "#") AS ?capName)
        BIND(CONCAT(?capName, "_Process") AS ?label)
        BIND(IRI(CONCAT("http://example.org/SkillModelling#", ?label)) AS ?process)

        FILTER NOT EXISTS { ?process a :CSS_TechnicalProcess }
        }
    """
    process_myjoghurt.update(q_process_myjoghurt)

    time_end = time.time()
    print(f"Time taken: {time_end - time_start} seconds")
    
    # print the process_myjoghurt
    print("process_myjoghurt:-----------------------------------------------------------------")
    for proc in onto.CSS_TechnicalProcess.instances():
        ins = [x.name for x in proc.CSS_hasInput]
        outs = [x.name for x in proc.CSS_hasOutput]
        print(proc.name, "inputs:", ins, "outputs:", outs)


    # process precedence by neighbor
    rule_process_precede_neighbor = Imp()
    rule_process_precede_neighbor.set_as_rule(
        "CSS_TechnicalProcess(?processA), CSS_TechnicalProcess(?processB), differentFrom(?processA, ?processB),  "
        "CSS_requiresCapabilityConstraint(?processA, ?CapabilityConstraintA), CSS_requiresCapabilityConstraint(?processB, ?CapabilityConstraintB),  "
        "CSS_references(?CapabilityConstraintA, ?ifaceA), CSS_references(?CapabilityConstraintB, ?ifaceB), "
        "CSS_matches(?ifaceA, ?ifaceB), differentFrom(?ifaceA, ?ifaceB)"
        "-> CSS_precedes(?processA, ?processB)"
    )
    
    # process precedence by input/output
    rule_process_precede_io = Imp()
    rule_process_precede_io.set_as_rule(
        "CSS_TechnicalProcess(?processA), CSS_TechnicalProcess(?processB), differentFrom(?processA, ?processB), "
        "CSS_requiresCapabilityConstraint(?processA, ?constraintA), CSS_requiresCapabilityConstraint(?processB, ?constraintB), "
        "CSS_references(?constraintA, ?ifaceA), CSS_references(?constraintB, ?ifaceB), "
        "IEC61360_hasDataElement(?ifaceA, ?deA), IEC61360_hasInstanceDescription(?deA, ?idA), IEC61360_hasNeighbor(?idA, \"Input\"), "
        "IEC61360_hasDataElement(?ifaceB, ?deB), IEC61360_hasInstanceDescription(?deB, ?idB), IEC61360_hasNeighbor(?idB, \"Output\"), "
        "-> CSS_precedes(?processA, ?processB)"
    )


    AllDifferent(onto.CSS_CapabilityConstraint.instances())
    AllDifferent(onto.CSS_Property.instances())
    AllDifferent(onto.CSS_TechnicalProcess.instances())
    sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True)   # debug=2

    print("precedes:-----------------------------------------------------------------")
    for p in onto.CSS_TechnicalProcess.instances():
        print(p.name, "→", [q.name for q in p.CSS_precedes])
       
    
# Save the ontology
onto.save("ABox_MyJoghurt.owl")




