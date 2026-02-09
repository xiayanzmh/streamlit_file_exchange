import streamlit as st
from datetime import datetime
import io
import threading

# Page configuration
st.set_page_config(
    page_title="File Exchange Hub",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS for better aesthetics
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .upload-container {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        margin-bottom: 2rem;
    }
    .file-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
        transition: transform 0.2s;
    }
    .file-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    }
    h1 {
        color: white;
        text-align: center;
        font-size: 3rem;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }
    .subtitle {
        color: #f0f0f0;
        text-align: center;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Global shared storage accessible across all sessions
# Using @st.cache_resource to create a singleton that persists across all sessions
@st.cache_resource
def get_shared_storage():
    """Returns a shared dictionary and lock for thread-safe file storage across all sessions"""
    return {"files": {}, "lock": threading.Lock()}

# Get the shared storage
shared_storage = get_shared_storage()

# Header
st.markdown("# 📁 File Exchange Hub")
st.markdown('<p class="subtitle">Upload, store, and download files with ease</p>', unsafe_allow_html=True)

# Create two columns for layout
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📤 Upload Files")
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Choose files to upload",
        accept_multiple_files=True,
        help="Upload one or multiple files to store in the app's cache"
    )
    
    if uploaded_files:
        # Process uploaded files
        with shared_storage["lock"]:
            for uploaded_file in uploaded_files:
                if uploaded_file.name not in shared_storage["files"]:
                    # Read file content and store in shared storage
                    file_content = uploaded_file.read()
                    shared_storage["files"][uploaded_file.name] = {
                        'content': file_content,
                        'type': uploaded_file.type,
                        'size': len(file_content),
                        'upload_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
        
        st.success(f"✅ Successfully uploaded {len(uploaded_files)} file(s)!")

with col2:
    st.markdown("### 📊 Storage Statistics")
    
    with shared_storage["lock"]:
        total_files = len(shared_storage["files"])
        total_size = sum(file_data['size'] for file_data in shared_storage["files"].values())
    
    # Convert bytes to readable format
    def format_bytes(bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} TB"
    
    # Display metrics
    metric_col1, metric_col2 = st.columns(2)
    with metric_col1:
        st.metric("Total Files", total_files)
    with metric_col2:
        st.metric("Total Size", format_bytes(total_size))

# Display uploaded files
st.markdown("---")
st.markdown("### 📥 Cached Files")

if shared_storage["files"]:
    # Add a clear all button
    if st.button("🗑️ Clear All Files", type="secondary"):
        with shared_storage["lock"]:
            shared_storage["files"].clear()
        st.rerun()
    
    # Display each file
    with shared_storage["lock"]:
        files_snapshot = dict(shared_storage["files"])
    
    for filename, file_data in files_snapshot.items():
        with st.container():
            file_col1, file_col2, file_col3 = st.columns([3, 2, 1])
            
            with file_col1:
                st.markdown(f"**📄 {filename}**")
                st.caption(f"Type: {file_data['type'] if file_data['type'] else 'Unknown'}")
            
            with file_col2:
                st.text(f"Size: {format_bytes(file_data['size'])}")
                st.caption(f"Uploaded: {file_data['upload_time']}")
            
            with file_col3:
                # Download button
                st.download_button(
                    label="⬇️ Download",
                    data=file_data['content'],
                    file_name=filename,
                    mime=file_data['type'],
                    key=f"download_{filename}"
                )
                
                # Delete button
                if st.button("❌", key=f"delete_{filename}", help="Delete this file"):
                    with shared_storage["lock"]:
                        if filename in shared_storage["files"]:
                            del shared_storage["files"][filename]
                    st.rerun()
            
            st.markdown("---")
else:
    st.info("👆 No files uploaded yet. Upload some files using the uploader above!")

# Sidebar with instructions
with st.sidebar:
    st.markdown("## 📖 How to Use")
    st.markdown("""
    1. **Upload Files**: Click the upload area and select one or more files
    2. **View Files**: See all uploaded files in the main area
    3. **Download**: Click the download button next to any file
    4. **Delete**: Remove individual files or clear all at once
    
    ---
    
    ### ℹ️ About
    This app stores files in shared memory, meaning:
    - Files are accessible from **all devices** on the network
    - Files persist as long as the app is running
    - Files are lost when the app is stopped
    - Perfect for temporary file exchange on local networks
    
    ---
    
    ### 🌐 Access on Network
    Run the app with:
    ```
    streamlit run app.py --server.address=0.0.0.0
    ```
    
    Then access from other devices using:
    ```
    http://[YOUR_IP]:8501
    ```
    """)
    
    st.markdown("---")
    st.markdown("**💡 Tip**: Keep this tab open to maintain your file cache!")
