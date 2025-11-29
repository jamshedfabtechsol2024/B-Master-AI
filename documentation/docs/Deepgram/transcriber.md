# Deepgram Audio Transcription 

##### FileName: `transcriber.py`

## Overview
This module provides functionality for transcribing audio files and URLs using the Deepgram API. The implementation is contained in the `DeepgramTranscriber` class, which supports both local file and URL-based audio transcription.

## Dependencies
- deepgram
- python-dotenv
- pathlib
- logging
- json
- os

## Environment Setup
The module requires environment variables to be set in a `.env` file:
- `DEEPGRAM_API_KEY`: Your Deepgram API key
- `DEEPGRAM_MODEL`: The Deepgram model to use for transcription

Example `.env` file:
```
DEEPGRAM_API_KEY=your_api_key_here
DEEPGRAM_MODEL=your_model_name
```

## Logging Configuration
The module implements INFO-level logging using Python's built-in logging module:
```python
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

## Class: DeepgramTranscriber

### Purpose
Provides methods for transcribing audio content using the Deepgram API, supporting both local files and URLs.

### Constructor
```python
def __init__(self)
```
Initializes a new DeepgramTranscriber instance with the configured API key.

### Methods

#### Transcribe File
```python
transcribe_file(file_path)
```
Transcribes an audio file from a local file path.

Parameters:
- `file_path`: String path to the audio file

Configuration:
- Uses the specified Deepgram model
- Enables punctuation
- Enables speaker diarization (speaker identification)

Returns:
- String containing the transcribed text

Raises:
- FileNotFoundError: If the audio file doesn't exist
- Exception: For other transcription-related errors

Example usage:
```python
transcriber = DeepgramTranscriber()
transcript = transcriber.transcribe_file("path/to/audio.mp3")
print(transcript)
```

#### Transcribe URL
```python
transcribe_url(url)
```
Transcribes audio content from a URL.

Parameters:
- `url`: String URL pointing to the audio content

Configuration:
- Uses the specified Deepgram model
- Enables smart formatting

Returns:
- String containing the transcribed text

Raises:
- Exception: For transcription-related errors

Example usage:
```python
transcriber = DeepgramTranscriber()
transcript = transcriber.transcribe_url("https://example.com/audio.mp3")
print(transcript)
```

## Deepgram Configuration Options

### File Transcription Options
```python
PrerecordedOptions(
    model=DEEPGRAM_MODEL,
    punctuate=True,
    diarize=True,
)
```
- `model`: Specified Deepgram model for transcription
- `punctuate`: Enables automatic punctuation
- `diarize`: Enables speaker identification

### URL Transcription Options
```python
PrerecordedOptions(
    model=DEEPGRAM_MODEL,
    smart_format=True,
)
```
- `model`: Specified Deepgram model for transcription
- `smart_format`: Enables intelligent formatting of the transcript

## Error Handling
- File existence is verified before attempting transcription
- All API calls are wrapped in try-except blocks
- Errors are logged using the configured logger
- Exceptions are re-raised after logging for proper error handling by the caller

## Best Practices
1. Always handle potential exceptions when calling transcription methods
2. Use appropriate file formats supported by Deepgram
3. Ensure stable internet connection for URL transcription
4. Monitor API usage and rate limits
5. Keep your API key secure using environment variables

## Example Implementation
```python
from transcriber import DeepgramTranscriber

def process_audio():
    try:
        transcriber = DeepgramTranscriber()
        
        # Transcribe local file
        local_transcript = transcriber.transcribe_file("audio/meeting.mp3")
        print("Local file transcript:", local_transcript)
        
        # Transcribe from URL
        url_transcript = transcriber.transcribe_url("https://example.com/audio.mp3")
        print("URL transcript:", url_transcript)
        
    except FileNotFoundError as e:
        print(f"File error: {e}")
    except Exception as e:
        print(f"Transcription error: {e}")

if __name__ == "__main__":
    process_audio()
```

## Notes
- The module is designed to work with various audio formats supported by Deepgram
- Transcription quality depends on the audio quality and chosen model
- API rate limits and pricing may apply based on your Deepgram plan
- Consider implementing caching for frequently accessed transcriptions
- Always check Deepgram's documentation for the latest API features and best practices

## Performance Considerations
1. File size impacts transcription time
2. Network speed affects URL transcription performance
3. Consider implementing async methods for batch processing
4. Monitor memory usage when handling large audio files
5. Implement appropriate timeouts for URL transcriptions
