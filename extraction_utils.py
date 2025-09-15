import langextract as lx
from datetime import datetime


def convert_df(ext_result):
    """Convert extraction results to dictionary with logging"""
    print(f"Processing {len(ext_result.extractions)} extractions...")
    dic = {}

    for r in ext_result.extractions:
        extraction_class = r.extraction_class
        print(f"Found {extraction_class}: {r.extraction_text}")

        if extraction_class not in dic:
            dic[extraction_class] = r.extraction_text
            print(f"Added new class '{extraction_class}' with value: {r.extraction_text}")
        else:
            dic[extraction_class] += " , " + r.extraction_text
            print(f"Appended to existing class '{extraction_class}': {r.extraction_text}")

    print(f"Final dictionary contains {len(dic)} unique extraction classes")
    return dic


def perform_extraction(text_content, examples, prompt):
    """Perform langextract extraction on text content"""
    try:

        # Perform extraction
        result = lx.extract(
            text_or_documents=text_content,
            prompt_description=prompt,
            examples=examples,
            #model_id="gemma3:4b",
            model_id="gemini-2.5-flash",
            api_key="AIzaSyDZ3W31wkp9GeHWulCRinC74sCR7-GpF-A",
            #model_url="http://localhost:11434",  # Endpoint URL for self-hosted model. Default Ollama server URL is used here.
            # fence_output=False,  # Whether to expect/generate fenced output (```json or ```yaml). When True, model is prompted to generate fenced output and the resolver expects it. When False, raw JSON/YAML is expected.
            # use_schema_constraints=False,  # Whether to generate schema constraints for models. LangExtract doesn't implement schema constraints for Ollama models yet
            # max_char_buffer=2000,  # Max number of characters for inference
            # extraction_passes=2,  # Number of sequential extraction attempts to improve recall and find additional entities. Defaults to 1 (standard single extraction). When > 1, the system performs multiple independent extractions and merges non-overlapping results.
            # temperature=0.0
        )
        print(f"Extraction results saved to extracted_entities.json")

        # Convert results to dictionary and iterate through key-values
        dic = convert_df(result)
        print("\n=== EXTRACTED KEY-VALUE PAIRS ===")

        # Save key-value pairs to a new file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        keyvalue_filename = f"extracted_keyvalues_{timestamp}.txt"

        with open(keyvalue_filename, 'w', encoding='utf-8') as kvfile:
            kvfile.write("=== EXTRACTED KEY-VALUE PAIRS ===\n\n")
            for key, value in dic.items():
                print(f"{key}: {value}")
                kvfile.write(f"{key}: {value}\n")

        print(f"\nKey-value pairs saved to: {keyvalue_filename}")

        return result, dic
    except Exception as e:
        print(f"Error with langextract: {e}")
        return None