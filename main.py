import PyPDF2
from datetime import datetime
import langextract as lx
import os

def extract_pdf_content(pdf_path):
    """Extract text content from PDF file"""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text_content = ""

            for page_num in range(len(reader.pages)):
                page = reader.pages[page_num]
                text_content += page.extract_text() + "\n"

        return text_content
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None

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

def save_to_timestamped_file(content, original_filename):
    """Save content to a timestamped text file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = os.path.splitext(original_filename)[0]
    output_filename = f"{base_name}_extracted_{timestamp}.txt"

    try:
        with open(output_filename, 'w', encoding='utf-8') as file:
            file.write(content)
        print(f"Content saved to: {output_filename}")
        return output_filename
    except Exception as e:
        print(f"Error saving file: {e}")
        return None

def extract_structured_data(text_content):
    """Extract structured data using langextract"""
    
    try:
        # Create extraction examples using lx.data
        examples = [
            lx.data.ExampleData(
                text="This document contains some information that is proprietary and confidential to 3Frames Software Labs Pvt Ltd, which shall  not be disclosed outside 3Frames Software Labs Pvt Ltd, transmitted, or duplicated, used in whole or in part for any purpose  other  than its intended  purpose.  Any use or disclosure  in whole  or in part of this information  without  express  written  permission  of 3Frames Software Labs Pvt  Ltd is prohibited.   Any other  company  and product  names  mentioned  are used for identification  purposes  only, and may be trademarks  of their respective  owners.  ",
                extractions=[
                    lx.data.Extraction(
                        extraction_class="Author",
                        extraction_text="mithun",
                        attributes={
                            "document_author": "Mithun Pattankar",
                        },
                    ),
                    lx.data.Extraction(
                        extraction_class="email",
                        extraction_text="mithun@3frameslab.com, pooja@gmail.com",
                        attributes={
                            "email_contact": "mithun@3frameslab.com",
                        },
                    ),
                    lx.data.Extraction(
                        extraction_class="objective",
                        extraction_text="provide comprehensive document for report, improving compliance",
                        attributes={
                            "objective": "The solution will ensure secure, timely, and filtered access to reports",
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="code",
                        extraction_text="DG/547",
                        attributes={
                            "prodject_code": "DG/547",
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="outOfScope",
                        extraction_text="any assumptions during implementation, internal logic applied, complex analysis",
                        attributes={
                            "outOfScope": "",
                        }
                    ),
                ]
            ),
        ]

        # Define extraction prompt
        prompt = "Extract the document author, email, out of scope, and objective from the document."

        # Perform extraction
        result = lx.extract(
        text_or_documents=text_content,
        prompt_description=prompt,
        examples=examples,
        model_id="gemma3:4b",
        #model_id="gemini-2.5-flash",
        #api_key="AIzaSyCDzOCdCFKEtm1Q4qb60wU3z447RShrMJA",
        model_url="http://localhost:11434",  # Endpoint URL for self-hosted model. Default Ollama server URL is used here.
        fence_output=False,  # Whether to expect/generate fenced output (```json or ```yaml). When True, model is prompted to generate fenced output and the resolver expects it. When False, raw JSON/YAML is expected.
        use_schema_constraints=False,  # Whether to generate schema constraints for models. LangExtract doesn't implement schema constraints for Ollama models yet
        max_char_buffer=2000,  # Max number of characters for inference
        extraction_passes=2,  # Number of sequential extraction attempts to improve recall and find additional entities. Defaults to 1 (standard single extraction). When > 1, the system performs multiple independent extractions and merges non-overlapping results.
        temperature=0.0
    )
        #result = extractor(text_content)
        print(f"Extraction results saved to extracted_entities.json")
        #lx.io.save_annotated_documents([result], output_name="outputFile.jsonl", output_dir=".")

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

        return result
    except Exception as e:
        print(f"Error with langextract: {e}")
        return None

def save_extracted_data(data, original_filename):
    """Save extracted structured data to file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = os.path.splitext(original_filename)[0]
    output_filename = f"{base_name}_structured_{timestamp}.txt"

    try:
        with open(output_filename, 'w', encoding='utf-8') as file:
            file.write("=== STRUCTURED DATA EXTRACTION ===\n\n")
            if isinstance(data, dict):
                for key, value in data.items():
                    file.write(f"{key}: {value}\n")
            else:
                file.write(str(data))

        print(f"Structured data saved to: {output_filename}")
        return output_filename
    except Exception as e:
        print(f"Error saving structured data: {e}")
        return None

def main():
    pdf_filename = "example.pdf"

    if not os.path.exists(pdf_filename):
        print(f"Error: {pdf_filename} not found in current directory")
        return

    print(f"Extracting content from {pdf_filename}...")
    content = extract_pdf_content(pdf_filename)

    if content:
        output_file = save_to_timestamped_file(content, pdf_filename)
        if output_file:
            print(f"PDF extraction completed successfully!")
            print(f"Extracted {len(content)} characters")

            # Extract structured data using langextract
            print("Extracting structured data with langextract...")
            structured_data = extract_structured_data(content)

            if structured_data:
                data_file = save_extracted_data(structured_data, pdf_filename)
                if data_file:
                    print("Structured data extraction completed!")
                    #print(f"Extracted data: {structured_data}")
            else:
                print("No structured data could be extracted")
    else:
        print("Failed to extract content from PDF")

if __name__ == "__main__":
    main()
