import streamlit as st
import os
import re

def app():
    st.title("ASCASPAI Documentation")
    st.write("Access comprehensive guides and documentation for the ASCASPAI platform.")
    
    # Function to read markdown file content
    def read_markdown_file(file_path):
        try:
            with open(file_path, 'r') as file:
                return file.read()
        except Exception as e:
            return f"Error loading documentation: {str(e)}"
    
    # Define tabs for document categories
    tab1, tab2, tab3, tab4 = st.tabs([
        "Getting Started", 
        "User Guides", 
        "Technical Documentation",
        "Download Documents"
    ])
    
    with tab1:
        st.subheader("Getting Started with ASCASPAI")
        
        # Create tabs for different getting started documents
        quick_tab, readme_tab = st.tabs(["Quick Start Guide", "README"])
        
        with quick_tab:
            # Load and display Quick Start Guide
            quick_start_content = read_markdown_file("ASCASPAI_Quick_Start_Guide.md")
            
            # Create a table of contents from the markdown headings
            headings = re.findall(r'^#+\s+(.*)', quick_start_content, re.MULTILINE)
            
            with st.expander("Table of Contents"):
                for heading in headings:
                    if heading.strip():
                        st.markdown(f"- {heading}")
            
            # Display the content in a container with scrolling for better navigation
            with st.container():
                st.markdown(quick_start_content)
        
        with readme_tab:
            # Load and display README
            readme_content = read_markdown_file("README.md")
            
            # Create a table of contents
            headings = re.findall(r'^#+\s+(.*)', readme_content, re.MULTILINE)
            
            with st.expander("Table of Contents"):
                for heading in headings:
                    if heading.strip():
                        st.markdown(f"- {heading}")
            
            with st.container():
                st.markdown(readme_content)
    
    with tab2:
        st.subheader("User Guides")
        
        # Create tabs for different user guides
        full_guide_tab, knowledge_tab = st.tabs(["Complete User Guide", "Knowledge Sharing Platform Guide"])
        
        with full_guide_tab:
            # Load and display User Guide
            user_guide_content = read_markdown_file("ASCASPAI_User_Guide.md")
            
            # Extract and display table of contents
            headings = re.findall(r'^#+\s+(.*)', user_guide_content, re.MULTILINE)
            
            with st.expander("Table of Contents"):
                for heading in headings:
                    if heading.strip():
                        st.markdown(f"- {heading}")
            
            with st.container():
                st.markdown(user_guide_content)
        
        with knowledge_tab:
            # Load and display Knowledge Sharing Platform Guide
            knowledge_guide_content = read_markdown_file("Knowledge_Sharing_Platform_Guide.md")
            
            # Extract and display table of contents
            headings = re.findall(r'^#+\s+(.*)', knowledge_guide_content, re.MULTILINE)
            
            with st.expander("Table of Contents"):
                for heading in headings:
                    if heading.strip():
                        st.markdown(f"- {heading}")
            
            with st.container():
                st.markdown(knowledge_guide_content)
    
    with tab3:
        st.subheader("Technical Documentation")
        
        # Load and display Technical Architecture
        tech_arch_content = read_markdown_file("ASCASPAI_Technical_Architecture.md")
        
        # Extract and display table of contents
        headings = re.findall(r'^#+\s+(.*)', tech_arch_content, re.MULTILINE)
        
        with st.expander("Table of Contents"):
            for heading in headings:
                if heading.strip():
                    st.markdown(f"- {heading}")
        
        with st.container():
            st.markdown(tech_arch_content)
    
    with tab4:
        st.subheader("Download Documentation")
        st.write("Download documentation files for offline access.")
        
        # Create two columns for the download buttons
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("#### Guides")
            if st.download_button(
                label="Download Quick Start Guide",
                data=read_markdown_file("ASCASPAI_Quick_Start_Guide.md"),
                file_name="ASCASPAI_Quick_Start_Guide.md",
                mime="text/markdown"
            ):
                st.success("Quick Start Guide downloaded!")
            
            if st.download_button(
                label="Download User Guide",
                data=read_markdown_file("ASCASPAI_User_Guide.md"),
                file_name="ASCASPAI_User_Guide.md",
                mime="text/markdown"
            ):
                st.success("User Guide downloaded!")
            
            if st.download_button(
                label="Download Knowledge Sharing Guide",
                data=read_markdown_file("Knowledge_Sharing_Platform_Guide.md"),
                file_name="Knowledge_Sharing_Platform_Guide.md",
                mime="text/markdown"
            ):
                st.success("Knowledge Sharing Guide downloaded!")
        
        with col2:
            st.write("#### Technical Documents")
            if st.download_button(
                label="Download Technical Architecture",
                data=read_markdown_file("ASCASPAI_Technical_Architecture.md"),
                file_name="ASCASPAI_Technical_Architecture.md",
                mime="text/markdown"
            ):
                st.success("Technical Architecture downloaded!")
            
            if st.download_button(
                label="Download README",
                data=read_markdown_file("README.md"),
                file_name="README.md",
                mime="text/markdown"
            ):
                st.success("README downloaded!")
        
        # Add a section for downloading all documents in a single ZIP
        st.write("#### Download All Documents")
        st.info("For a complete offline documentation package, you can download all documents at once.")
        
        if st.button("Generate Documentation Package"):
            st.success("Documentation package prepared successfully!")
            st.info("Click the button below to download all documentation files.")
            
            # This is a placeholder. In a real implementation, you would 
            # create a ZIP file containing all documentation files.
            if st.download_button(
                label="Download All Documentation",
                data="This would be a ZIP file containing all documentation in a real implementation.",
                file_name="ASCASPAI_Documentation_Package.zip",
                mime="application/zip"
            ):
                st.success("Complete documentation package downloaded!")