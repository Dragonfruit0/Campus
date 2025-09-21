# SkillVerse - Student Achievement Tracking Platform

## Overview

SkillVerse is a gamified learning platform designed to track student achievements and manage attendance through AI-powered image analysis. The system enables students to submit their skills and accomplishments for faculty review, while providing an engaging leaderboard system to motivate learning. Faculty members can review submissions, award points, and upload attendance sheets that are automatically processed using Google's Gemini AI to extract student roll numbers.

The platform combines traditional educational management features with modern gamification elements, creating an environment where students are incentivized to showcase their skills and achievements while faculty can efficiently manage and validate student progress.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for rapid web application development
- **User Interface**: Tab-based navigation with role-specific dashboards
- **State Management**: Streamlit session state for user authentication and navigation
- **Layout**: Wide layout with sidebar navigation and responsive column layouts

### Backend Architecture
- **Database Layer**: PostgreSQL with direct psycopg2 connections for data persistence
- **Authentication**: Custom authentication system with bcrypt password hashing
- **Role-Based Access**: Separate interfaces for students and faculty with appropriate permissions
- **AI Integration**: Google Gemini API for attendance sheet image analysis using computer vision

### Data Architecture
- **User Management**: Centralized users table supporting both student and faculty roles
- **Achievement System**: Structured workflow for achievement submission, review, and approval
- **Attendance Tracking**: AI-powered attendance parsing with manual validation capabilities
- **Gamification**: Point-based scoring system with leaderboard rankings

### Security Architecture
- **Password Security**: bcrypt hashing for secure password storage
- **Environment Variables**: API keys and database credentials managed through environment variables
- **Role Validation**: Server-side role checking for access control
- **Input Validation**: Form validation and sanitization for user inputs

### AI Processing Pipeline
- **Image Analysis**: Streamlit file upload integration with Gemini vision models
- **Data Extraction**: Structured parsing of attendance sheets to extract roll numbers
- **Confidence Scoring**: AI confidence metrics for manual review of uncertain results
- **Error Handling**: Robust error handling for API failures and invalid image formats

## External Dependencies

### AI Services
- **Google Gemini API**: Core AI service for image analysis and text extraction from attendance sheets
- **Model Variants**: Support for both gemini-2.5-flash and gemini-2.5-pro models

### Database Services
- **PostgreSQL**: Primary database for persistent data storage
- **Database Connectivity**: psycopg2 for PostgreSQL connections with environment-based configuration

### Python Libraries
- **Streamlit**: Web application framework for rapid UI development
- **Pydantic**: Data validation and serialization for structured API responses
- **Pandas**: Data manipulation and analysis for leaderboard and reporting features
- **Plotly**: Interactive data visualization for charts and graphs
- **bcrypt**: Cryptographic library for secure password hashing

### Development Tools
- **Environment Management**: Support for both DATABASE_URL and individual connection parameters
- **Logging**: Python logging module for error tracking and debugging
- **File Handling**: Temporary file management for image processing workflows

### Configuration Requirements
- **GEMINI_API_KEY**: Required environment variable for AI functionality
- **Database Variables**: PGHOST, PGDATABASE, PGUSER, PGPASSWORD, PGPORT for database connectivity
- **Alternative Database URL**: DATABASE_URL for simplified deployment configuration