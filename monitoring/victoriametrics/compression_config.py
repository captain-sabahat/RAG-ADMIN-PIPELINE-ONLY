# 10x compression settings
"""
VictoriaMetrics compression settings for 10x savings
"""
class CompressionConfig:
    """Configuration for VictoriaMetrics compression"""
    
    # Enable time-series compression
    COMPRESSION_ENABLED = True
    
    # Compression level (0-22, higher = better compression)
    COMPRESSION_LEVEL = 10
    
    # Data retention (days)
    RETENTION_DAYS = 30
    
    # Enable downsampling for old metrics
    DOWNSAMPLE_OLD_DATA = True

# [PRODUCTION]: Make these configurable via environment
