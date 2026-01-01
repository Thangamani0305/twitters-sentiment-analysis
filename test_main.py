import pytest
from .main import app, get_db_connection, validate_login, add_user_to_db

# Mock the database connection
@pytest.fixture
def mock_db_connection(mocker):
    mock_conn = mocker.patch('main.get_db_connection')
    return mock_conn

# Fixture to set up the Flask test client
@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret_key'
    with app.test_client() as client:
        yield client

# Test the database connection
def test_get_db_connection_success(mock_db_connection):
    mock_db_connection.return_value = True
    conn = get_db_connection()
    assert conn is not None

# Test login validation success
def test_validate_login_success(mock_db_connection):
    mock_cursor = mock_db_connection.return_value.cursor.return_value
    mock_cursor.fetchall.return_value = [(1, 'test@example.com', 'password')]
    user_id, error = validate_login('test@example.com', 'password')
    assert user_id == 1
    assert error is None

# Test login validation failure
def test_validate_login_failure(mock_db_connection):
    mock_cursor = mock_db_connection.return_value.cursor.return_value
    mock_cursor.fetchall.return_value = []
    user_id, error = validate_login('test@example.com', 'wrongpassword')
    assert user_id is None
    assert error == "Invalid credentials"

# Test adding a user to the database
def test_add_user_to_db_success(mock_db_connection):
    mock_cursor = mock_db_connection.return_value.cursor.return_value
    mock_cursor.fetchall.return_value = [(1, 'test@example.com', 'password')]
    user_id, error = add_user_to_db('Test User', 'test@example.com', 'password')
    assert user_id == 1
    assert error is None

# Test adding a user with missing fields
def test_add_user_to_db_missing_fields():
    user_id, error = add_user_to_db('', 'test@example.com', 'password')
    assert user_id is None
    assert error == "Name, email, and password are required"

# Test the login route
def test_login_route(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'login' in response.data.lower()

# Test the register route
def test_register_route(client):
    response = client.get('/register')
    assert response.status_code == 200
    assert b'register' in response.data.lower()

# Test the home route without login
def test_home_route_without_login(client):
    response = client.get('/home')
    assert response.status_code == 302  # Redirect to login
    assert response.location.endswith('/')  # Redirects to the login page

# Test the login validation route
def test_login_validation_route(client, mocker):
    mocker.patch('main.validate_login', return_value=(1, None))
    response = client.post('/login_validation', data={'email': 'test@example.com', 'password': 'password'})
    assert response.status_code == 302  # Redirect to home
    assert response.location.endswith('/home')

# Test the add user route
def test_add_user_route(client, mocker):
    mocker.patch('main.add_user_to_db', return_value=(1, None))
    response = client.post('/add_user', data={'uname': 'Test User', 'uemail': 'test@example.com', 'upassword': 'password'})
    assert response.status_code == 302  # Redirect to home
    assert response.location.endswith('/home')

# Test the logout route
def test_logout_route(client):
    with client.session_transaction() as session:
        session['user_id'] = 1  # Simulate a logged-in user
    response = client.get('/logout')
    assert response.status_code == 302  # Redirect to login
    assert response.location.endswith('/')