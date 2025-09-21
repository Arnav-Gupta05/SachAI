# main.py
from agents.fact_checker import fact_check_text
from agents.image_analyzer import analyze_image

if __name__ == "__main__":
    # --- Configuration ---

    text_claim = "Late last night, officials from the Indian Space Research Organization (ISRO) reportedly detected a series of unprecedented meteor fragments heading toward Mumbai."

    image_path = "https://images.hindustantimes.com/img/2022/04/03/1600x900/meteor_shower_chinese_rocket_maharashtra_mp_gujara_1648945103218_1648945103379.png"


    # --- Agent Execution Logic ---
    if image_path:
        # If an image_path is provided, call the image analyzer agent.
        print("\n--- Image Analysis + Fact Check ---")
        result = analyze_image(image_path, text_claim)
        print(result)
    elif text_claim:
        # If only a text_claim is provided, call the text-only fact-checker.
        print("\n--- Fact Check Result ---")
        result = fact_check_text(text_claim)
        print(result)
    else:
        # Handle cases where no input is provided.
        print("Please provide a text_claim or an image_path to begin.")