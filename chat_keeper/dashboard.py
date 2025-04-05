"""Streamlit dashboard for browsing and searching conversations."""

import streamlit as st
from chat_keeper.storage import ConversationStorage

# Initialize storage
storage = ConversationStorage()

# Page config
st.set_page_config(
    page_title="Chat Keeper",
    page_icon="💬",
    layout="wide"
)

st.title("💬 Chat Keeper")
st.caption("Browse and search your AI conversation history")

# Sidebar for search and filters
with st.sidebar:
    st.header("Search & Filter")
    search_query = st.text_input("Search conversations", placeholder="Enter keywords...")
    
    # Get all unique tags
    all_convs = storage.list_conversations()
    all_tags = set()
    for conv in all_convs:
        all_tags.update(conv.get("tags", []))
    
    selected_tag = st.selectbox(
        "Filter by tag",
        options=[""] + sorted(list(all_tags)),
        format_func=lambda x: "All tags" if x == "" else x
    )
    
    st.divider()
    
    # Export section
    st.header("Export")
    export_format = st.radio("Format", ["JSON", "Markdown"])
    
    if st.button("Export All", type="primary"):
        fmt = export_format.lower()
        content = storage.export_all(format=fmt)
        ext = "json" if fmt == "json" else "md"
        st.download_button(
            label=f"Download .{ext}",
            data=content,
            file_name=f"chat_export.{ext}",
            mime="application/json" if fmt == "json" else "text/markdown"
        )

# Main content area
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Conversations")
    
    # Apply filters
    conversations = storage.list_conversations(
        search=search_query if search_query else None,
        tag=selected_tag if selected_tag else None
    )
    
    if not conversations:
        st.info("No conversations found. Start saving some chats!")
    else:
        for conv in conversations:
            with st.container():
                if st.button(
                    f"📄 {conv['title']}",
                    key=conv['id'],
                    use_container_width=True
                ):
                    st.session_state.selected_conv = conv['id']
                
                # Show metadata
                meta_cols = st.columns(2)
                with meta_cols[0]:
                    st.caption(f"🕐 {conv['timestamp'][:10]}")
                with meta_cols[1]:
                    st.caption(f"💬 {conv['message_count']} msgs")
                
                if conv.get('tags'):
                    st.caption(f"🏷️ {', '.join(conv['tags'])}")
                
                st.divider()

with col2:
    st.subheader("Conversation Details")
    
    selected_id = st.session_state.get('selected_conv')
    
    if selected_id:
        conversation = storage.get_conversation(selected_id)
        
        if conversation:
            # Header
            st.markdown(f"### {conversation['title']}")
            st.caption(f"Created: {conversation['timestamp']}")
            
            if conversation.get('tags'):
                st.markdown(" ".join([f"`{tag}`" for tag in conversation['tags']]))
            
            st.divider()
            
            # Messages
            for msg in conversation['messages']:
                role = msg['role']
                content = msg['content']
                
                if role == 'user':
                    st.markdown(f"**🧑 User:**")
                    st.markdown(content)
                else:
                    st.markdown(f"**🤖 Assistant:**")
                    st.markdown(content)
                
                st.markdown("")
            
            # Delete button
            st.divider()
            if st.button("🗑️ Delete Conversation", type="secondary"):
                storage.delete_conversation(selected_id)
                st.session_state.selected_conv = None
                st.rerun()
    else:
        st.info("Select a conversation from the list to view details.")