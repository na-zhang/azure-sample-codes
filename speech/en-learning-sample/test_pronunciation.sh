#!/bin/bash
# Test script for pronunciation assessment

echo "================================================"
echo "Azure Speech Pronunciation Assessment - Test"
echo "================================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Check if ffmpeg is available
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is not installed"
    echo "Install it with: sudo apt-get install ffmpeg"
    exit 1
fi

echo "✓ Python 3: $(python3 --version)"
echo "✓ FFmpeg: $(ffmpeg -version | head -1)"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip install -q -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Test with existing audio file
if [ -f "PhiEnglish1_left.mp3" ]; then
    echo "================================================"
    echo "Test 1: Unscripted Assessment (No Reference)"
    echo "================================================"
    python3 pronunciation_assessment.py PhiEnglish1_left.mp3

    echo ""
    echo "================================================"
    echo "Test 2: Scripted Assessment (With Reference)"
    echo "================================================"
    python3 pronunciation_assessment.py PhiEnglish1_left.mp3 \
        "Hello and welcome to today's English lesson" \
        --output test_results.json

    echo ""
    if [ -f "test_results.json" ]; then
        echo "✓ Results saved to test_results.json"
    fi
else
    echo "⚠ Test audio file PhiEnglish1_left.mp3 not found"
    echo "Usage: python3 pronunciation_assessment.py <audio_file> [reference_text]"
fi

echo ""
echo "================================================"
echo "Tests completed!"
echo "================================================"
