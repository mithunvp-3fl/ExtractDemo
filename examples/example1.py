import PyPDF2
from datetime import datetime
import os
import langextract as lx
import streamlit as st
import tempfile
from extraction_utils import perform_extraction

def extract_pdf_content(pdf_file):
    """Extract text content from PDF file or file-like object"""
    try:
        if hasattr(pdf_file, 'read'):
            # File-like object (uploaded file)
            reader = PyPDF2.PdfReader(pdf_file)
        else:
            # File path string
            with open(pdf_file, 'rb') as file:
                reader = PyPDF2.PdfReader(file)

        text_content = ""
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            text_content += page.extract_text() + "\n"

        return text_content
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None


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
                lx.data.Extraction(
                    extraction_class="Time Line",
                    extraction_text="closure time for deliverables of various module name",
                    attributes={
                        "deliverable": "module",
                        "closure time": "1 -2 weeks from understanding",
                    }
                ),
                lx.data.Extraction(
                    extraction_class="OfferValidity",
                    extraction_text="validity of the offer from the proposal",
                    attributes={
                        "validity": ""
                    }
                ),
            ]
        ),
    ]

    # Define extraction prompt
    prompt = "Extract the document author, email, out of scope, time line and objective, validity from the document. Extract exact words."

    return perform_extraction(text_content, examples, prompt)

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

def streamlit_app():
    """Streamlit web application for PDF extraction"""
    st.title("PDF Content Extractor")
    st.write("Upload a PDF file to extract its content and structured data")

    # File upload control
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")


        if st.button("Extract Content"):
            with st.spinner("Extracting content from PDF..."):
                # Extract content from uploaded PDF
                content = extract_pdf_content(uploaded_file)

                if content:
                    st.success("PDF content extracted successfully!")
                    st.write(f"Extracted {len(content)} characters")

                    # Save extracted content to timestamped file
                    output_file = save_to_timestamped_file(content, uploaded_file.name)
                    if output_file:
                        st.info(f"Raw content saved to: {output_file}")

                    # Show preview of extracted content
                    #st.subheader("Extracted Content Preview")
                    #st.text_area("Content", content[:1000] + ("..." if len(content) > 1000 else ""), height=200)

                    # Extract structured data
                    with st.spinner("Extracting structured data..."):
                        extraction_result = extract_structured_data(content)

                        if extraction_result:
                            structured_data, dic = extraction_result
                            data_file = save_extracted_data(structured_data, uploaded_file.name)
                            if data_file:
                                st.success("Structured data extraction completed!")
                                st.info(f"Structured data saved to: {data_file}")

                                # Display extracted key-value pairs
                                st.subheader("Extracted Key-Value Pairs")
                                for key, value in dic.items():
                                    st.write(f"**{key}:** {value}")
                        else:
                            st.warning("No structured data could be extracted")
                else:
                    st.error("Failed to extract content from PDF")

def main():
    """Main function - can run either CLI or Streamlit mode"""
    # Check if running in Streamlit
    try:
        # This will work only when running with Streamlit
        streamlit_app()
    except:
        # Fallback to CLI mode for backward compatibility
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
                extraction_result = extract_structured_data(content)

                if extraction_result:
                    structured_data, dic = extraction_result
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
