from owlready2 import *

onto = get_ontology("ABox_UR5e.owl").load()
SkillModelling = onto.get_namespace("http://example.org/SkillModelling#")
# SWRLB = onto.get_namespace("http://www.w3.org/2003/11/swrlb#")
rdfs = onto.get_namespace("http://www.w3.org/2000/01/rdf-schema#")

with onto:

    ###################################################################################
    # ---------------------------------Gear Assembly: ---------------------------------
    ###################################################################################    
    shafte_in_hole_rule = Imp()
    shafte_in_hole_rule.set_as_rule(
        "CSS_Product(?shaft), CSS_Product(?hole), "
        "CSS_hasProperty(?shaft, ?shaftinterface), CSS_hasProperty(?hole, ?holeinterface), "
        "IEC61360_hasDataElement(?shaftinterface, ?shaftDE), IEC61360_hasDataElement(?holeinterface, ?holeDE), "
        "IEC61360_hasInstanceDescription(?shaftDE, ?shaftID), IEC61360_hasInstanceDescription(?holeDE, ?holeID), "

        "IEC61360_hasShape(?shaftID, ?shaftShape), IEC61360_hasShape(?holeID, ?holeShape), "
        "IEC61360_hasContactType(?shaftID, ?shaftCT), IEC61360_hasContactType(?holeID, ?holeCT), "
        "IEC61360_hasDiameter(?shaftID, ?shaftD), IEC61360_hasDiameter(?holeID, ?holeD), "
        "IEC61360_hasLength(?shaftID, ?shaftL), IEC61360_hasDepth(?holeID, ?holeL), "

        "IEC61360_hasContactProcess(?shaftID, ?shaftCP), IEC61360_hasContactProcess(?holeID, ?holeCP), "
        "equal(?shaftShape, ?holeShape), "
        "equal(?shaftCP, ?holeCP), "
        "IEC61360_hasContactType(?shaftID, \"insert_Male\"), IEC61360_hasContactType(?holeID,  \"insert_Female\"), "
        "lessThanOrEqual(?shaftD, ?holeD), add(?a, ?shaftD, 2), greaterThanOrEqual(?a, ?holeD), "
        # "lessThan(?shaftL, ?holeL), "
        "differentFrom(?shaft, ?hole) "
        "-> CSS_matches(?shaftinterface, ?holeinterface)"
    )


    # screw_in_hole_rule = Imp()
    # screw_in_hole_rule.set_as_rule(
    #     "CSS_Product(?screw), CSS_Product(?hole), "
    #     "CSS_hasProperty(?screw, ?screwnutinterface), CSS_hasProperty(?hole, ?holescrewinterface), "
    #     "IEC61360_hasDataElement(?screwnutinterface, ?screwDE), IEC61360_hasDataElement(?holescrewinterface, ?holeDE), "
    #     "IEC61360_hasInstanceDescription(?screwDE, ?screwID), IEC61360_hasInstanceDescription(?holeDE, ?holeID), "
    #     "IEC61360_hasShape(?screwID, ?screwShape), IEC61360_hasShape(?holeID, ?holeShape), "
    #     "IEC61360_hasContactType(?screwID, ?screwCT), IEC61360_hasContactType(?holeID, ?holeCT), "
    #     "IEC61360_hasThreadDiameter(?screwID, ?screwD), IEC61360_hasDiameter(?holeID, ?holeD), "
    #     "IEC61360_hasNutLength(?screwID, ?screwL), IEC61360_hasDepth(?holeID, ?holeL), "
    #     "IEC61360_hasContactProcess(?screwID, ?screwCP), IEC61360_hasContactProcess(?holeID, ?holeCP), "
    #     "equal(?screwShape, ?holeShape), "
    #     "equal(?screwCP, ?holeCP), "
    #     "IEC61360_hasContactType(?screwID, \"insert_Male\"), IEC61360_hasContactType(?holeID,  \"insert_Female\"), "
    #     "lessThanOrEqual(?screwD, ?holeD), add(?a, ?screwD, 2), greaterThanOrEqual(?a, ?holeD), "
    #     "lessThan(?screwL, ?holeL), "
    #     "differentFrom(?screw, ?hole) "
    #     "-> CSS_matches(?screwnutinterface, ?holescrewinterface)"
    # )

    Gear_on_Shaft_rule = Imp()
    Gear_on_Shaft_rule.set_as_rule(
        "CSS_Product(?gear), CSS_Product(?shaft), "
        "CSS_hasProperty(?gear, ?gearboreinterface), CSS_hasProperty(?shaft, ?shaftendinterface), "
        "IEC61360_hasDataElement(?gearboreinterface, ?gearDE), IEC61360_hasDataElement(?shaftendinterface, ?shaftDE), "
        "IEC61360_hasInstanceDescription(?gearDE, ?gearID), IEC61360_hasInstanceDescription(?shaftDE, ?shaftID), "
        "IEC61360_hasShape(?gearID, ?gearShape), IEC61360_hasShape(?shaftID, ?shaftShape), "
        "IEC61360_hasContactType(?gearID, ?gearCT), IEC61360_hasContactType(?shaftID, ?shaftCT), "
        "IEC61360_hasLength(?gearID, ?gearL), IEC61360_hasLength(?shaftID, ?shaftL), "
        "IEC61360_hasWidth(?gearID, ?gearW), IEC61360_hasWidth(?shaftID, ?shaftW), "
        "IEC61360_hasHeight(?gearID, ?gearH), IEC61360_hasHeight(?shaftID, ?shaftH), "
        "IEC61360_hasContactProcess(?gearID, ?gearCP), IEC61360_hasContactProcess(?shaftID, ?shaftCP), "
        "equal(?gearCP, ?shaftCP), "
        "equal(?gearShape, ?shaftShape), "
        "IEC61360_hasContactType(?gearID, \"insert_Female\"), IEC61360_hasContactType(?shaftID,  \"insert_Male\"), "
        "lessThanOrEqual(?shaftL, ?gearL), add(?a, ?shaftL, 2), greaterThanOrEqual(?a, ?gearL), "
        "lessThanOrEqual(?shaftW, ?gearW), add(?b, ?shaftW, 2), greaterThanOrEqual(?b, ?gearW), "
        "differentFrom(?gear, ?shaft) "
        "-> CSS_matches(?gearboreinterface, ?shaftendinterface)"
    )       


    # Gear_on_Screw_rule = Imp()
    # Gear_on_Screw_rule.set_as_rule(
    #     "CSS_Product(?gear), CSS_Product(?screw), "
    #     "CSS_hasProperty(?gear, ?gearboreinterface), CSS_hasProperty(?screw, ?screwshankinterface), "
    #     "IEC61360_hasDataElement(?gearboreinterface, ?gearDE), IEC61360_hasDataElement(?screwshankinterface, ?screwDE), "
    #     "IEC61360_hasInstanceDescription(?gearDE, ?gearID), IEC61360_hasInstanceDescription(?screwDE, ?screwID), "
    #     "IEC61360_hasShape(?gearID, ?gearShape), IEC61360_hasShape(?screwID, ?screwShape), "
    #     "IEC61360_hasContactType(?gearID, ?gearCT), IEC61360_hasContactType(?screwID, ?screwCT), "
    #     "IEC61360_hasDiameter(?gearID, ?gearD), IEC61360_hasDiameter(?screwID, ?screwD), "
    #     "IEC61360_hasHeight(?gearID, ?gearH), IEC61360_hasHeight(?screwID, ?screwH), "
    #     "IEC61360_hasContactProcess(?gearID, ?gearCP), IEC61360_hasContactProcess(?screwID, ?screwCP), "
    #     "equal(?gearCP, ?screwCP), "
    #     "equal(?gearShape, ?screwShape), "
    #     "IEC61360_hasContactType(?gearID, \"insert_Female\"), IEC61360_hasContactType(?screwID,  \"insert_Male\"), "
    #     "lessThanOrEqual(?screwD, ?gearD), add(?a, ?screwD, 2), greaterThanOrEqual(?a, ?gearD), "
    #     "lessThanOrEqual(?gearH, ?screwH), "
    #     "differentFrom(?gear, ?screw) "
    #     "-> CSS_matches(?gearboreinterface, ?screwshankinterface)"
    # )

    # Gear_with_Gear_rule = Imp()
    # Gear_with_Gear_rule.set_as_rule(
    #     "CSS_Product(?gear1), CSS_Product(?gear2), "
    #     "CSS_hasProperty(?gear1, ?gear1gearinterface), CSS_hasProperty(?gear2, ?gear2gearinterface), "
    #     "IEC61360_hasDataElement(?gear1gearinterface, ?gear1DE), IEC61360_hasDataElement(?gear2gearinterface, ?gear2DE), "
    #     "IEC61360_hasInstanceDescription(?gear1DE, ?gear1ID), IEC61360_hasInstanceDescription(?gear2DE, ?gear2ID), "
    #     "IEC61360_hasShape(?gear1ID, ?gear1Shape), IEC61360_hasShape(?gear2ID, ?gear2Shape), "
    #     "IEC61360_hasContactType(?gear1ID, ?gear1CT), IEC61360_hasContactType(?gear2ID, ?gear2CT), "
    #     "IEC61360_hasModule(?gear1ID, ?gear1M), IEC61360_hasModule(?gear2ID, ?gear2M), "
    #     "IEC61360_hasPressureAngle(?gear1ID, ?gear1PA), IEC61360_hasPressureAngle(?gear2ID, ?gear2PA), "
    #     "IEC61360_hasContactProcess(?gear1ID, ?gear1CP), IEC61360_hasContactProcess(?gear2ID, ?gear2CP), "
    #     "equal(?gear1CP, ?gear2CP), "
    #     "equal(?gear1Shape, ?gear2Shape), "
    #     "equal(?gear1CT, ?gear2CT), "
    #     "equal(?gear1M, ?gear2M), "
    #     "equal(?gear1PA, ?gear2PA), "
    #     "differentFrom(?gear1, ?gear2) "
    #     "-> CSS_matches(?gear1gearinterface, ?gear2gearinterface)"
    # )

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

    ##################################################################################
    # ---------------------------------Desk Cleanup: --------------------------------
    ##################################################################################
    # Product inside Product:
    Product_inside_Product_rule = Imp()
    Product_inside_Product_rule.set_as_rule(
        "CSS_Product(?product1), CSS_Product(?product2), differentFrom(?product1, ?product2), "
        "CSS_hasProperty(?product1, ?insidegeometry), CSS_hasProperty(?product2, ?overallgeometry), "
        "IEC61360_hasDataElement(?insidegeometry, ?insidegeometryDE), IEC61360_hasDataElement(?overallgeometry, ?overallgeometryDE), "
        "IEC61360_hasInstanceDescription(?insidegeometryDE, ?insidegeometryID), IEC61360_hasInstanceDescription(?overallgeometryDE, ?overallgeometryID), "
        "IEC61360_hasInsideLength(?insidegeometryID, ?insidegeometryL), IEC61360_hasInsideWidth(?insidegeometryID, ?insidegeometryW), IEC61360_hasInsideHeight(?insidegeometryID, ?insidegeometryH), "
        "IEC61360_hasOverallLength(?overallgeometryID, ?overallgeometryL), IEC61360_hasOverallWidth(?overallgeometryID, ?overallgeometryW), IEC61360_hasOverallHeight(?overallgeometryID, ?overallgeometryH), "
        "IEC61360_hasContactType(?insidegeometryID, ?insidegeometryCT), IEC61360_hasContactType(?overallgeometryID, ?overallgeometryCT), "
        "equal(?insidegeometryCT, \"place_inside\"), equal(?overallgeometryCT, \"place_inside\"), "
        "greaterThanOrEqual(?insidegeometryL, ?overallgeometryL), "
        "greaterThanOrEqual(?insidegeometryW, ?overallgeometryW), "
        "greaterThanOrEqual(?insidegeometryH, ?overallgeometryH), "
        "-> CSS_matches(?insidegeometry, ?overallgeometry) " 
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


    
    ###################################################################################
    # ---------------------------------Technical Process: --------------------------------
    ###################################################################################
    start_time = time.time()
    # For every pair of products A and B that match, look up their contact process (e.g., insert). Then create a new process individual called insert_A_B, make it a CSS_TechnicalProcess, give it inputs A and B, give it an output called A_B, and store a label as an rdfs:comment.
    process_product = onto.world.as_rdflib_graph()
    q_process_product = """
        PREFIX :    <http://example.org/SkillModelling#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        INSERT {
        ?process a :CSS_TechnicalProcess ;
                :CSS_hasInput  ?prodA ;
                :CSS_hasInput  ?prodB ;
                :CSS_hasOutput ?outputA ;
                :CSS_hasOutput ?outputB ;
                rdfs:comment   ?label .
        ?outputA a :CSS_Product .
        ?outputB a :CSS_Product .
        }
        WHERE {
        ?prodA a :CSS_Product ; :CSS_hasProperty ?propA .
        ?prodB a :CSS_Product ; :CSS_hasProperty ?propB .
        ?propA :CSS_matches ?propB .

        ?propA :IEC61360_hasDataElement ?deA .
        ?deA  :IEC61360_hasInstanceDescription ?idA .
        ?idA  :IEC61360_hasContactProcess ?procA .

        ?propB :IEC61360_hasDataElement ?deB .
        ?deB  :IEC61360_hasInstanceDescription ?idB .
        ?idB  :IEC61360_hasContactProcess ?procB .

        FILTER (?procA = ?procB)
        FILTER (STR(?prodA) < STR(?prodB))      # ← canonical order

        BIND(STRAFTER(STR(?prodA), "#") AS ?aName)
        BIND(STRAFTER(STR(?prodB), "#") AS ?bName)
        BIND(CONCAT(?procA, "_", ?aName, "_", ?bName) AS ?label)
        BIND(IRI(CONCAT("http://example.org/SkillModelling#", ?label)) AS ?process)
        BIND(IRI(CONCAT("http://example.org/SkillModelling#", ?aName, "_", ?bName)) AS ?outputA)
        BIND(IRI(CONCAT("http://example.org/SkillModelling#", ?bName, "_", ?aName)) AS ?outputB)

        FILTER NOT EXISTS { ?process a :CSS_TechnicalProcess }
        }
    """
    process_product.update(q_process_product)


    process_grasp = onto.world.as_rdflib_graph()
    q_process_grasp = """
        PREFIX :     <http://example.org/SkillModelling#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        INSERT {
        ?proc a :CSS_TechnicalProcess ;
                :CSS_hasInput  ?prod ;
                :CSS_hasOutput ?prod ;
                rdfs:comment   ?label .
        # optional convenience links
        ?prod :CSS_isInputFor  ?proc .
        ?prod :CSS_isOutputFor ?proc .
        }
        WHERE {
        # Capability → gripper interface
        ?cap a :CSS_Capability ;
            :CSS_CapabilityIsSpecifiedBy ?gripIF .
        ?gripIF a :CSS_Property ;
                :IEC61360_hasDataElement ?gDE .
        ?gDE :IEC61360_hasInstanceDescription ?gID .
        

        # Product → product interface
        ?prod a :CSS_Product ;
                :CSS_hasProperty ?prodIF .
        ?prodIF a :CSS_Property ;
                :IEC61360_hasDataElement ?pDE .
        ?pDE :IEC61360_hasInstanceDescription ?pID .
        ?pID :IEC61360_hasGraspProcess ?graspProcessName .
        # grasp process name should be grasp
        # FILTER(?graspProcessName = "grasp")

        # Already inferred by SWRL
        ?gripIF :CSS_matches ?prodIF .

        # Names
        BIND(STRAFTER(STR(?prod),  "#") AS ?prodName)
        BIND(STRAFTER(STR(?gripIF), "#") AS ?gripIFLocal)
        # Strip expected suffix to get the gripper name
        BIND(REPLACE(?gripIFLocal, "_GraspInterface$", "") AS ?gripperName)
        

        # Final label and IRI
        # change grasp to grasp process name
        BIND(CONCAT(?gripperName, "_", ?graspProcessName, "_", ?prodName) AS ?label)
        BIND(IRI(CONCAT("http://example.org/SkillModelling#", ?label)) AS ?proc)

        # Avoid duplicates if re-run
        FILTER NOT EXISTS { ?proc a :CSS_TechnicalProcess }
        }
    """
    process_grasp.update(q_process_grasp)
    
    print(time.time() - start_time)
    
    print("############################################################")
    print("CSS_TechnicalProcess:---------------------------------------")
    print("############################################################")
    for proc in onto.CSS_TechnicalProcess.instances():
        ins = [x.name for x in proc.CSS_hasInput]
        outs = [x.name for x in proc.CSS_hasOutput]
        print(proc.name, "inputs:", ins, "outputs:", outs)


    ###################################################################################
    # ---------------------------------Process Precedes Process: ----------------------
    ###################################################################################
    # Grasp precedes assembly chain
    rule_grasp_precede = Imp()
    rule_grasp_precede.set_as_rule(
        "CSS_TechnicalProcess(?graspProc), CSS_TechnicalProcess(?assemblyProc), differentFrom(?graspProc, ?assemblyProc), "
        "CSS_hasInput(?graspProc, ?prod), CSS_hasOutput(?graspProc, ?prod), CSS_hasInput(?assemblyProc, ?prod), CSS_hasInput(?assemblyProc, ?prod1), differentFrom(?prod, ?prod1), "
        "CSS_hasProperty(?prod, ?feat), CSS_hasProperty(?prod1, ?feat1), "
        "IEC61360_hasDataElement(?feat, ?aDE), IEC61360_hasInstanceDescription(?aDE, ?aID), IEC61360_hasGraspProcess(?aID, ?graspProcess), notEqual(?graspProcess, \"press\"), notEqual(?graspProcess, \"push\"), "
        "IEC61360_hasDataElement(?feat1, ?bDE), IEC61360_hasInstanceDescription(?bDE, ?bID), IEC61360_hasContactProcess(?bID, ?cp), notEqual(?cp, \"place\"), "
        "-> CSS_precedes(?graspProc, ?assemblyProc)"
    )

    # place precedes push ------------Desk Cleanup: 
    rule_place_precede_push = Imp()
    rule_place_precede_push.set_as_rule(
        "CSS_TechnicalProcess(?placeProc), CSS_TechnicalProcess(?pushProc), differentFrom(?placeProc, ?pushProc), "
        "CSS_hasInput(?placeProc, ?prod), CSS_hasInput(?placeProc, ?prod1), CSS_hasInput(?pushProc, ?prod1), CSS_hasOutput(?pushProc, ?prod1), differentFrom(?prod, ?prod1), "
        "CSS_hasProperty(?prod, ?feat), CSS_hasProperty(?prod1, ?feat1), "
        "IEC61360_hasDataElement(?feat, ?aDE), IEC61360_hasInstanceDescription(?aDE, ?aID), IEC61360_hasContactProcess(?aID, \"place\"), "
        "IEC61360_hasDataElement(?feat1, ?bDE), IEC61360_hasInstanceDescription(?bDE, ?bID), IEC61360_hasGraspProcess(?bID, \"push\"), "
        "-> CSS_precedes(?placeProc, ?pushProc)"
    )


    # Product precedence
    rule_product_precede_1 = Imp()
    rule_product_precede_1.set_as_rule(
        "CSS_TechnicalProcess(?pA), CSS_TechnicalProcess(?pB), differentFrom(?pA, ?pB), "
        "CSS_hasInput(?pA, ?prodA1), CSS_hasInput(?pA, ?prodA2), differentFrom(?prodA1, ?prodA2), "
        "CSS_hasInput(?pB, ?prodB1), CSS_hasInput(?pB, ?prodB2), differentFrom(?prodB1, ?prodB2), "
        "sameAs(?prodA1, ?prodB1), "
        "CSS_hasProperty(?prodA1, ?featA1), CSS_hasProperty(?prodA2, ?featA2), CSS_matches(?featA1, ?featA2), "
        "CSS_hasProperty(?prodB1, ?featB1), CSS_hasProperty(?prodB2, ?featB2), CSS_matches(?featB1, ?featB2), "
        "IEC61360_hasDataElement(?featA1, ?aDE), IEC61360_hasInstanceDescription(?aDE, ?aID), IEC61360_hasPosition(?aID, \"bottom\"), "
        "IEC61360_hasDataElement(?featB1, ?bDE), IEC61360_hasInstanceDescription(?bDE, ?bID), IEC61360_hasPosition(?bID, \"top\") "
        "-> CSS_precedes(?pA, ?pB)"
    )

    AllDifferent(onto.CSS_TechnicalProcess.instances())
    AllDifferent(onto.CSS_Product.instances())
    sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True)   # debug=2
    
    print("############################################################")
    print("CSS_TechnicalProcess precedes:------------------------------")
    print("############################################################")
    for p in onto.CSS_TechnicalProcess.instances():
        print(p.name, "→", [q.name for q in p.CSS_precedes])


    
    
# Save the ontology
onto.save("ABox_UR5e_reasoned.owl")



