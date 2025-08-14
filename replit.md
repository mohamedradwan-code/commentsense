# YouTube Comments Analyzer

## Overview

This is a YouTube Comments Analyzer application built with Streamlit that analyzes the sentiment of YouTube video comments. The application fetches the first 100 comments from a given YouTube video URL using the YouTube Data API v3 and performs sentiment analysis using a custom rule-based approach with positive and negative word lists. Users can input any YouTube URL format (youtube.com/watch, youtu.be, shorts) and get instant sentiment statistics with visualizations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web framework for rapid prototyping and deployment
- **UI Components**: Uses Streamlit's built-in components including text input, buttons, columns, and visualization widgets
- **State Management**: Leverages Streamlit's session state for maintaining analysis results and processing status across user interactions
- **Visualization**: Integrates Plotly Express and Plotly Graph Objects for interactive charts and data visualization

### Backend Architecture
- **Modular Design**: Separated into distinct modules for clean code organization:
  - `app.py`: Main Streamlit application and UI logic
  - `youtube_api.py`: YouTube Data API integration and URL parsing
  - `sentiment_analyzer.py`: Custom sentiment analysis engine
- **API Integration**: Direct HTTP requests to YouTube Data API v3 using the requests library
- **Sentiment Analysis**: Rule-based approach using predefined positive and negative word dictionaries rather than machine learning models for simplicity and speed

### Data Processing Pipeline
- **URL Parsing**: Supports multiple YouTube URL formats including standard watch URLs, youtu.be short links, and YouTube Shorts
- **Comment Extraction**: Fetches top-level comments (first 100) using YouTube's commentThreads endpoint
- **Text Processing**: Cleans comments by removing URLs, email addresses, and normalizing whitespace
- **Sentiment Scoring**: Calculates sentiment scores based on word matching against positive/negative dictionaries

### Error Handling
- **API Key Validation**: Graceful handling of missing or invalid YouTube API keys
- **URL Validation**: Robust parsing of various YouTube URL formats with fallback error handling
- **Rate Limiting**: Respects YouTube API limits with built-in result limiting

## External Dependencies

### Core Dependencies
- **Streamlit**: Web application framework for creating the user interface
- **Pandas**: Data manipulation and analysis for processing comment data
- **Plotly Express & Graph Objects**: Interactive data visualization and charting
- **Requests**: HTTP library for making API calls to YouTube Data API

### Third-party APIs
- **YouTube Data API v3**: Primary data source for fetching video comments
  - Requires API key configuration via environment variables
  - Uses commentThreads endpoint for retrieving comment data
  - Supports pagination and text format specification

### Environment Configuration
- **YT_API_KEY**: Required environment variable for YouTube Data API authentication
- The application expects this to be configured in the deployment environment

### Deployment Considerations
- **Streamlit Cloud Ready**: Designed for easy deployment on Streamlit's cloud platform
- **Minimal Dependencies**: Uses lightweight libraries to reduce deployment complexity
- **Environment Variables**: Follows standard practices for API key management in production environments