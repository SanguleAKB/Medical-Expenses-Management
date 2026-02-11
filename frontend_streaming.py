import streamlit as st
from backend_langgraph import chatbot, retrieve_all_threads,submit_async_task
from langchain_core.messages import HumanMessage,AIMessage, ToolMessage
import uuid
from google import genai
from google.genai import types
import queue

# **************************************** utility functions *************************
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []
    st.session_state['processed_images'] = []  # Reset processed images

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

def process_image_with_gemini(image_file):
    """
    Process image with Google's Gemini API
    """
    try:
        # Read image bytes
        image_bytes = image_file.getvalue()

        api_key = "AIzaSyB8utb9Uvfab7xocz1rZerH9WeLbrjzk58"


        # Create Gemini client once
        client = genai.Client(api_key=api_key)

        # Generate content with image analysis
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=image_file.type,
                ),
                'Analyze this image in detail. Describe what you see, identify key objects, any text present, colors, composition, and any other relevant information that might be useful for answering questions about this image.'
            ]
        )
        
        return {
            'success': True,
            'analysis': response.text,
            'image_bytes': image_bytes,
            'media_type': image_file.type
        }
            
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def get_image_context():
    """Get concatenated context from all processed images"""
    if not st.session_state.get('processed_images'):
        return ""
    
    context = "\n\n--- Images Context ---\n"
    for idx, img_data in enumerate(st.session_state['processed_images'], 1):
        context += f"\nImage {idx} ({img_data['name']}):\n{img_data['analysis']}\n"
    context += "--- End of Images Context ---\n\n"
    return context

# **************************************** Session Setup ******************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

if 'processed_images' not in st.session_state:
    st.session_state['processed_images'] = []

add_thread(st.session_state['thread_id'])

# **************************************** Sidebar UI *********************************
st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

# Image Upload Section
st.sidebar.header('📷 Upload Images')
uploaded_files = st.sidebar.file_uploader(
    "Choose images to analyze",
    type=['png', 'jpg', 'jpeg', 'webp', 'gif'],
    accept_multiple_files=True,
    key='image_uploader'
)

if uploaded_files:
    for uploaded_file in uploaded_files:
        # Check if this image was already processed
        already_processed = any(
            img['name'] == uploaded_file.name 
            for img in st.session_state['processed_images']
        )
        
        if not already_processed:
            with st.sidebar.expander(f"📤 {uploaded_file.name}"):
                st.image(uploaded_file, caption=uploaded_file.name, use_container_width=True)
                
                if st.button(f"🔍 Analyze", key=f"analyze_{uploaded_file.name}"):
                    with st.spinner('🤖 Processing image with Gemini...'):
                        result = process_image_with_gemini(uploaded_file)
                        
                        if result['success']:
                            st.success('✅ Image processed successfully!')
                            with st.expander("View Analysis"):
                                st.write(result['analysis'])
                            
                            # Store the processed image data
                            st.session_state['processed_images'].append({
                                'name': uploaded_file.name,
                                'analysis': result['analysis'],
                                'image_bytes': result['image_bytes'],
                                'media_type': result['media_type']
                            })
                            
                            # Add system message about new image
                            st.session_state['message_history'].append({
                                'role': 'assistant', 
                                'content': f"📷 Image '{uploaded_file.name}' has been analyzed and is now available for questions."
                            })
                        else:
                            st.error(f"❌ Error: {result.get('error', 'Unknown error')}")

# Display processed images
if st.session_state['processed_images']:
    st.sidebar.header('✅ Processed Images')
    st.sidebar.caption(f"{len(st.session_state['processed_images'])} image(s) in context")
    
    for idx, img_data in enumerate(st.session_state['processed_images']):
        with st.sidebar.expander(f"📷 {img_data['name']}"):
            # Show a preview of the analysis
            analysis_preview = img_data['analysis'][:150]
            if len(img_data['analysis']) > 150:
                analysis_preview += "..."
            st.caption(analysis_preview)
            
            # Button to view full analysis
            if st.button(f"👁️ View Full Analysis", key=f"view_{idx}"):
                st.info(img_data['analysis'])
            
            # Button to remove image
            if st.button(f"🗑️ Remove", key=f"remove_{idx}"):
                st.session_state['processed_images'].pop(idx)
                st.rerun()

st.sidebar.markdown("---")
st.sidebar.header('💬 My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id), key=f"thread_{thread_id}"):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        temp_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
            temp_messages.append({'role': role, 'content': msg.content})
        st.session_state['message_history'] = temp_messages

# **************************************** Main UI ************************************
st.title("💬 AI Chatbot with Image Analysis")

# Show processed images count with helpful message
if st.session_state['processed_images']:
    image_count = len(st.session_state['processed_images'])
    st.info(f"📷 {image_count} image{'s' if image_count > 1 else ''} available - You can ask questions about {'them' if image_count > 1 else 'it'}!")
else:
    st.info("👈 Upload and analyze images in the sidebar to ask questions about them!")

# Loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

user_input = st.chat_input('Ask me anything (including questions about your uploaded images)...')


if user_input:
    # Show user's message
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {"thread_id": st.session_state["thread_id"]},
        "run_name": "chat_turn",
    }

    # Assistant streaming block
    with st.chat_message("assistant"):
        # Use a mutable holder so the generator can set/modify it
        status_holder = {"box": None}

        def ai_only_stream():
            event_queue: queue.Queue = queue.Queue()

            async def run_stream():
                try:
                    async for message_chunk, metadata in chatbot.astream(
                        {"messages": [HumanMessage(content=user_input)]},
                        config=CONFIG,
                        stream_mode="messages",
                    ):
                        event_queue.put((message_chunk, metadata))
                except Exception as exc:
                    event_queue.put(("error", exc))
                finally:
                    event_queue.put(None)

            submit_async_task(run_stream())

            while True:
                item = event_queue.get()
                if item is None:
                    break
                message_chunk, metadata = item
                if message_chunk == "error":
                    raise metadata

                # Lazily create & update the SAME status container when any tool runs
                if isinstance(message_chunk, ToolMessage):
                    tool_name = getattr(message_chunk, "name", "tool")
                    if status_holder["box"] is None:
                        status_holder["box"] = st.status(
                            f"🔧 Using `{tool_name}` …", expanded=True
                        )
                    else:
                        status_holder["box"].update(
                            label=f"🔧 Using `{tool_name}` …",
                            state="running",
                            expanded=True,
                        )

                # Stream ONLY assistant tokens
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content

        ai_message = st.write_stream(ai_only_stream())

        # Finalize only if a tool was actually used
        if status_holder["box"] is not None:
            status_holder["box"].update(
                label="✅ Tool finished", state="complete", expanded=False
            )

    # Save assistant message
    st.session_state["message_history"].append(
        {"role": "assistant", "content": ai_message}
    )