from Agentic_AI.agents.fact_checker import fact_check_text
from Agentic_AI.agents.image_analyzer import analyze_image


if __name__ == "__main__":
    # Example: Only text
    text_claim = "Heavy rains over the past 48 hours have caused unprecedented flooding in central India, particularly in Madhya Pradesh and surrounding areas. Local authorities have reported that over 50,000 people have been evacuated from low-lying regions, with dozens of villages completely submerged.The Indian Meteorological Department (IMD) issued red alerts across the state, warning residents to stay indoors and avoid travel. Rescue teams, including the National Disaster Response Force (NDRF), have been deployed to affected areas.Officials say that several roads and bridges have been washed away, cutting off access to remote villages. Relief camps have been set up in major towns to accommodate displaced families, and emergency supplies are being distributed.Experts warn that the flooding could worsen if the heavy rainfall continues over the next few days, urging citizens to take precautions."
    # Text-only fact check
    print("\n--- Fact Check Result ---")
    print(fact_check_text(text_claim))

    # Example: Image + text
    image_path = "flood_image.jpg"
    # text_claim = "This image shows the devastating floods in Madhya Pradesh, India, in 2023."
    print("\n--- Image Analysis + Fact Check ---")
    image_analysis_result = analyze_image(image_path, text_claim)
    # print(analyze_image(image_path, text_claim))
    print(image_analysis_result)


