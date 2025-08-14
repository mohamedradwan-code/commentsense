import streamlit as st
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from youtube_api import YouTubeAPI
from sentiment_analyzer import SentimentAnalyzer
import time

# Configure page
st.set_page_config(
    page_title="YouTube Comments Analyzer",
    page_icon="📊",
    layout="wide"
)

# Initialize session state
if 'analysis_results' not in st.session_state:
    st.session_state.analysis_results = None
if 'analyzing' not in st.session_state:
    st.session_state.analyzing = False

def main():
    st.title("📊 YouTube Comments Analyzer")
    st.markdown("Paste a YouTube video link and get quick sentiment stats (first 100 comments).")
    
    # Input section
    col1, col2 = st.columns([4, 1])
    
    with col1:
        video_url = st.text_input(
            "YouTube Video URL",
            placeholder="https://www.youtube.com/watch?v=...",
            help="Supports youtube.com/watch, youtu.be, and shorts URLs"
        )
    
    with col2:
        st.write("")  # Add spacing
        st.write("")  # Add spacing
        analyze_button = st.button("🔍 Analyze", type="primary", use_container_width=True)
    
    # Analysis logic
    if analyze_button and video_url.strip():
        analyze_comments(video_url.strip())
    elif analyze_button and not video_url.strip():
        st.error("Please paste a YouTube video URL.")
    
    # Display results
    if st.session_state.analysis_results:
        display_results(st.session_state.analysis_results)

def analyze_comments(video_url):
    """Analyze comments for the given YouTube video URL"""
    st.session_state.analyzing = True
    
    # Progress bar
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Initialize API and analyzer
        api_key = os.getenv("YT_API_KEY")
        if not api_key:
            st.error("⚠️ Server missing YT_API_KEY environment variable")
            return
        
        youtube_api = YouTubeAPI(api_key)
        sentiment_analyzer = SentimentAnalyzer()
        
        # Step 1: Extract video ID
        status_text.text("🔍 Extracting video ID...")
        progress_bar.progress(20)
        
        video_id = youtube_api.extract_video_id(video_url)
        if not video_id:
            st.error("❌ Invalid YouTube URL. Please check the format.")
            return
        
        # Step 2: Fetch comments
        status_text.text("📥 Fetching comments from YouTube...")
        progress_bar.progress(40)
        
        comments = youtube_api.fetch_comments(video_id)
        if not comments:
            st.warning("⚠️ No comments found for this video.")
            return
        
        # Step 3: Analyze sentiment
        status_text.text("🧠 Analyzing sentiment...")
        progress_bar.progress(70)
        
        results = sentiment_analyzer.analyze_comments(comments)
        
        # Step 4: Complete
        status_text.text("✅ Analysis complete!")
        progress_bar.progress(100)
        
        time.sleep(0.5)  # Brief pause to show completion
        
        # Store results
        st.session_state.analysis_results = results
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
    except Exception as e:
        st.error(f"❌ Error during analysis: {str(e)}")
        progress_bar.empty()
        status_text.empty()
    finally:
        st.session_state.analyzing = False

def display_results(results):
    """Display analysis results"""
    st.markdown("---")
    st.subheader("📈 Analysis Results")
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Comments", results['total'])
    
    with col2:
        avg_score = results['avg_score']
        sentiment_emoji = "😊" if avg_score > 0.1 else "😐" if avg_score > -0.1 else "😞"
        st.metric("Average Sentiment", f"{avg_score:.3f} {sentiment_emoji}")
    
    with col3:
        st.metric("Positive", results['counts']['positive'], delta=f"{results['counts']['positive']/results['total']*100:.1f}%")
    
    with col4:
        st.metric("Negative", results['counts']['negative'], delta=f"-{results['counts']['negative']/results['total']*100:.1f}%", delta_color="inverse")
    
    # Sentiment distribution chart
    st.subheader("📊 Sentiment Distribution")
    
    # Create pie chart
    labels = ['Positive', 'Neutral', 'Negative']
    values = [results['counts']['positive'], results['counts']['neutral'], results['counts']['negative']]
    colors = ['#2e7d32', '#757575', '#d32f2f']
    
    fig = px.pie(
        values=values,
        names=labels,
        color_discrete_sequence=colors,
        title="Comment Sentiment Breakdown"
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=400, showlegend=True)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Sentiment score histogram
    st.subheader("📈 Sentiment Score Distribution")
    
    scores = [comment['score'] for comment in results['sample']]
    fig_hist = px.histogram(
        x=scores,
        nbins=20,
        title="Distribution of Individual Comment Scores",
        labels={'x': 'Sentiment Score', 'y': 'Number of Comments'},
        color_discrete_sequence=['#2e7d32']
    )
    fig_hist.add_vline(x=0, line_dash="dash", line_color="white", annotation_text="Neutral")
    fig_hist.update_layout(height=400)
    
    st.plotly_chart(fig_hist, use_container_width=True)
    
    # Top comments sections
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("😊 Most Positive Comments")
        with st.expander("View top 3 positive comments", expanded=True):
            for i, comment in enumerate(results['top_positive'][:3], 1):
                with st.container():
                    st.markdown(f"**#{i} (Score: {comment['score']:.3f})**")
                    st.markdown(f"*{comment['text']}*")
                    st.markdown("---")
    
    with col2:
        st.subheader("😞 Most Negative Comments")
        with st.expander("View top 3 negative comments", expanded=True):
            for i, comment in enumerate(results['top_negative'][:3], 1):
                with st.container():
                    st.markdown(f"**#{i} (Score: {comment['score']:.3f})**")
                    st.markdown(f"*{comment['text']}*")
                    st.markdown("---")
    
    # Sample comments
    st.subheader("📝 Sample Comments (up to 20)")
    
    with st.expander("View sample comments with scores", expanded=False):
        sample_df = pd.DataFrame(results['sample'][:20])
        sample_df['sentiment'] = sample_df['score'].apply(
            lambda x: '😊 Positive' if x > 0.15 else '😞 Negative' if x < -0.15 else '😐 Neutral'
        )
        sample_df = sample_df.rename(columns={'score': 'Score', 'text': 'Comment', 'sentiment': 'Sentiment'})
        sample_df['Score'] = sample_df['Score'].round(3)
        
        st.dataframe(
            sample_df[['Sentiment', 'Score', 'Comment']],
            use_container_width=True,
            height=400
        )
    
    # Download results
    st.subheader("💾 Export Results")
    
    # Prepare CSV data
    csv_data = pd.DataFrame(results['sample'])
    csv_data['sentiment_label'] = csv_data['score'].apply(
        lambda x: 'Positive' if x > 0.15 else 'Negative' if x < -0.15 else 'Neutral'
    )
    
    csv = csv_data.to_csv(index=False)
    
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name=f"youtube_comments_analysis_{int(time.time())}.csv",
        mime="text/csv"
    )

if __name__ == "__main__":
    main()
