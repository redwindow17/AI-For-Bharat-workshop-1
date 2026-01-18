"""Logging configuration for Bedrock Content Summarizer"""
import logging
import sys

def setup_logging(log_level=logging.INFO):
    """
    Configure logging for the application
    
    Args:
        log_level: Logging level (default: INFO)
    """
    # Create logger
    logger = logging.getLogger('bedrock_summarizer')
    logger.setLevel(log_level)
    
    # Remove existing handlers
    logger.handlers = []
    
    # Create console handler with formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    return logger

# Create default logger instance
logger = setup_logging()
