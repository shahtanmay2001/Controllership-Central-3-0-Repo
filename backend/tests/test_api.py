"""
API endpoint tests using pytest and httpx
"""
import pytest
from httpx import AsyncClient
from app.main import app


@pytest.fixture
async def client():
    """Create test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def auth_headers(client):
    """Get authentication headers with valid token"""
    # Login to get token
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "admin@eaton.com",
            "password": "Admin@123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    token = data["access_token"]
    
    return {"Authorization": f"Bearer {token}"}


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    @pytest.mark.asyncio
    async def test_login_success(self, client):
        """Test successful login"""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "admin@eaton.com",
                "password": "Admin@123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "admin@eaton.com",
                "password": "WrongPassword"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    @pytest.mark.asyncio
    async def test_login_missing_fields(self, client):
        """Test login with missing fields"""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "admin@eaton.com"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    @pytest.mark.asyncio
    async def test_refresh_token(self, client):
        """Test token refresh"""
        # First login
        login_response = await client.post(
            "/api/auth/login",
            json={
                "email": "admin@eaton.com",
                "password": "Admin@123"
            }
        )
        refresh_token = login_response.json()["refresh_token"]
        
        # Refresh token
        response = await client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    @pytest.mark.asyncio
    async def test_logout(self, client, auth_headers):
        """Test logout"""
        response = await client.post(
            "/api/auth/logout",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Successfully logged out"


class TestActivitiesEndpoints:
    """Test activities endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_activities_list(self, client, auth_headers):
        """Test getting activities list"""
        response = await client.get(
            "/api/activities",
            headers=auth_headers,
            params={"page": 1, "page_size": 10}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert isinstance(data["items"], list)
    
    @pytest.mark.asyncio
    async def test_get_activities_with_filters(self, client, auth_headers):
        """Test getting activities with filters"""
        response = await client.get(
            "/api/activities",
            headers=auth_headers,
            params={
                "page": 1,
                "page_size": 10,
                "segment": "Electrical",
                "in_transition_scope": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
    
    @pytest.mark.asyncio
    async def test_get_activity_by_id(self, client, auth_headers):
        """Test getting single activity by ID"""
        # First get list to get an ID
        list_response = await client.get(
            "/api/activities",
            headers=auth_headers,
            params={"page": 1, "page_size": 1}
        )
        
        if list_response.json()["items"]:
            activity_id = list_response.json()["items"][0]["id"]
            
            response = await client.get(
                f"/api/activities/{activity_id}",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == activity_id
    
    @pytest.mark.asyncio
    async def test_get_activity_not_found(self, client, auth_headers):
        """Test getting non-existent activity"""
        response = await client.get(
            "/api/activities/999999",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_unauthorized_access(self, client):
        """Test accessing activities without authentication"""
        response = await client.get("/api/activities")
        
        assert response.status_code == 401


class TestWorkTransitionsEndpoints:
    """Test work transitions endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_work_transitions_list(self, client, auth_headers):
        """Test getting work transitions list"""
        response = await client.get(
            "/api/work-transitions",
            headers=auth_headers,
            params={"page": 1, "page_size": 10}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert isinstance(data["items"], list)
    
    @pytest.mark.asyncio
    async def test_get_work_transition_by_id(self, client, auth_headers):
        """Test getting single work transition by ID"""
        # First get list
        list_response = await client.get(
            "/api/work-transitions",
            headers=auth_headers,
            params={"page": 1, "page_size": 1}
        )
        
        if list_response.json()["items"]:
            transition_id = list_response.json()["items"][0]["id"]
            
            response = await client.get(
                f"/api/work-transitions/{transition_id}",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == transition_id


class TestIssuesEndpoints:
    """Test issues endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_issues_list(self, client, auth_headers):
        """Test getting issues list"""
        response = await client.get(
            "/api/issues",
            headers=auth_headers,
            params={"page": 1, "page_size": 10}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert isinstance(data["items"], list)
    
    @pytest.mark.asyncio
    async def test_get_issues_with_severity_filter(self, client, auth_headers):
        """Test getting issues with severity filter"""
        response = await client.get(
            "/api/issues",
            headers=auth_headers,
            params={
                "page": 1,
                "page_size": 10,
                "severity": "High"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data


class TestPaginationAndSorting:
    """Test pagination and sorting"""
    
    @pytest.mark.asyncio
    async def test_pagination_page_1(self, client, auth_headers):
        """Test first page"""
        response = await client.get(
            "/api/activities",
            headers=auth_headers,
            params={"page": 1, "page_size": 10}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 10
        assert len(data["items"]) <= 10
    
    @pytest.mark.asyncio
    async def test_pagination_different_page_sizes(self, client, auth_headers):
        """Test different page sizes"""
        for page_size in [10, 25, 50, 100]:
            response = await client.get(
                "/api/activities",
                headers=auth_headers,
                params={"page": 1, "page_size": page_size}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["page_size"] == page_size
            assert len(data["items"]) <= page_size
    
    @pytest.mark.asyncio
    async def test_pagination_last_page(self, client, auth_headers):
        """Test accessing last page"""
        # Get total count
        response = await client.get(
            "/api/activities",
            headers=auth_headers,
            params={"page": 1, "page_size": 10}
        )
        
        data = response.json()
        total = data["total"]
        page_size = 10
        last_page = (total + page_size - 1) // page_size
        
        # Get last page
        response = await client.get(
            "/api/activities",
            headers=auth_headers,
            params={"page": last_page, "page_size": page_size}
        )
        
        assert response.status_code == 200
