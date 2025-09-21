from Agentic_AI.agents.fact_checker import fact_check_text
from Agentic_AI.agents.image_analyzer import analyze_image


if __name__ == "__main__":
    text_claim="ISRO Achieves Major Milestone in Gaganyaan Mission with Successful Drogue Parachute Test. The Indian Space Research Organisation (ISRO) successfully conducted a crucial test of the drogue parachute system for its ambitious Gaganyaan human spaceflight mission. The test, held at a facility in Uttar Pradesh, simulated the re-entry conditions of the crew module.Drogue parachutes are the first to be deployed upon re-entry; their primary function is to stabilize the module and reduce its velocity to a safe level before the main parachutes are opened. Today's successful test validates the system's design and performance, marking a significant step forward in ensuring the safety of the astronauts for India's first crewed mission to space"
    # Text-only fact check
    print("\n--- Fact Check Result ---")
    print(fact_check_text(text_claim))

    # Example: Image + text

    image_path = "AirDrop.jpg"
    # image_path = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTPxlnWnaA4kqAcO5fMCHcHgb-FBdOryJjQyA&s"
    # text_claim = "This image shows the devastating floods in Madhya Pradesh, India, in 2023."
    print("\n--- Image Analysis + Fact Check ---")
    image_analysis_result = analyze_image(image_path, text_claim)
    # print(analyze_image(image_path, text_claim))
    print(image_analysis_result)


