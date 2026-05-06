"""
Unit tests for authentication services
"""
import pytest
from datetime import datetime, timedelta
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    verify_token
)


class TestPasswordHashing:
    """Test password hashing functions"""
    
    def test_password_hash(self):
        """Test password hashing"""
        password = "Test@123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert hashed.startswith("$2b$")  # bcrypt prefix
    
    def test_password_verification_success(self):
        """Test successful password verification"""
        password = "Test@123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_password_verification_failure(self):
        """Test failed password verification"""
        password = "Test@123"
        wrong_password = "Wrong@123"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_different_passwords_different_hashes(self):
        """Test that same password produces different hashes"""
        password = "Test@123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        assert hash1 != hash2  # bcrypt uses random salt


class TestJWTTokens:
    """Test JWT token creation and verification"""
    
    def test_create_access_token(self):
        """Test access token creation"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_refresh_token(self):
        """Test refresh token creation"""
        data = {"sub": "test@example.com"}
        token = create_refresh_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_verify_valid_token(self):
        """Test verification of valid token"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        
        payload = verify_token(token)
        
        assert payload is not None
        assert payload.get("sub") == "test@example.com"
        assert "exp" in payload
    
    def test_verify_expired_token(self):
        """Test verification of expired token"""
        data = {"sub": "test@example.com"}
        # Create token that expires immediately
        token = create_access_token(data, expires_delta=timedelta(seconds=-1))
        
        payload = verify_token(token)
        
        assert payload is None  # Expired tokens return None
    
    def test_verify_invalid_token(self):
        """Test verification of invalid token"""
        invalid_token = "invalid.token.string"
        
        payload = verify_token(invalid_token)
        
        assert payload is None
    
    def test_token_contains_expiration(self):
        """Test that token contains expiration claim"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        payload = verify_token(token)
        
        assert "exp" in payload
        assert isinstance(payload["exp"], int)


class TestTokenExpiration:
    """Test token expiration behavior"""
    
    def test_access_token_default_expiration(self):
        """Test default access token expiration (8 hours)"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        payload = verify_token(token)
        
        exp_timestamp = payload["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        now = datetime.utcnow()
        
        time_diff = exp_datetime - now
        
        # Should expire in approximately 8 hours (480 minutes)
        assert 470 <= time_diff.total_seconds() / 60 <= 490
    
    def test_refresh_token_default_expiration(self):
        """Test default refresh token expiration (7 days)"""
        data = {"sub": "test@example.com"}
        token = create_refresh_token(data)
        payload = verify_token(token)
        
        exp_timestamp = payload["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        now = datetime.utcnow()
        
        time_diff = exp_datetime - now
        
        # Should expire in approximately 7 days
        assert 6.9 <= time_diff.total_seconds() / 86400 <= 7.1
    
    def test_custom_expiration(self):
        """Test custom token expiration"""
        data = {"sub": "test@example.com"}
        custom_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta=custom_delta)
        payload = verify_token(token)
        
        exp_timestamp = payload["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        now = datetime.utcnow()
        
        time_diff = exp_datetime - now
        
        # Should expire in approximately 30 minutes
        assert 29 <= time_diff.total_seconds() / 60 <= 31
