"""
User management API endpoints.
"""
import math
from typing import Optional
from uuid import UUID

from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Q
from asgiref.sync import sync_to_async
from fastapi import APIRouter, HTTPException, Query, status

from app.django_app.apps.users.models import User
from app.api.schemas.users import (
    HealthResponse,
    UserCreate,
    UserListResponse,
    UserResponse,
    UserUpdate,
)

router = APIRouter(prefix="/api/v1", tags=["users"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """
    Health check endpoint with database connection verification.

    Returns:
        HealthResponse: Service and database status
    """
    try:
        User.objects.count()
        database_status = "connected"
    except Exception:
        database_status = "disconnected"

    return HealthResponse(
        status="ok",
        database=database_status
    )


@sync_to_async
def list_users_sync(
    page: int,
    page_size: int,
    is_active: Optional[bool],
    role: Optional[str],
    search: Optional[str],
) -> UserListResponse:
    queryset = User.objects.all()

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    if role:
        if role == 'admin':
            queryset = queryset.filter(is_superuser=True)
        elif role == 'staff':
            queryset = queryset.filter(is_staff=True, is_superuser=False)
        elif role == 'user':
            queryset = queryset.filter(is_staff=False, is_superuser=False)

    if search:
        queryset = queryset.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(name__icontains=search)
        )

    total = queryset.count()
    pages = math.ceil(total / page_size) if total > 0 else 1
    offset = (page - 1) * page_size
    users = list(queryset[offset:offset + page_size])

    user_responses = [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            name=user.name,
            avatar=user.avatar,
            is_active=user.is_active,
            is_staff=user.is_staff,
            is_superuser=user.is_superuser,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login,
            role=user.get_role(),
        )
        for user in users
    ]

    return UserListResponse(
        users=user_responses,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/users", response_model=UserListResponse)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Number of users per page"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    role: Optional[str] = Query(None, description="Filter by role (admin, staff, user)"),
    search: Optional[str] = Query(None, description="Search in username, email, or name"),
) -> UserListResponse:
    """
    List users with pagination and filtering.

    Args:
        page: Page number (1-indexed)
        page_size: Number of users per page (max 100)
        is_active: Filter by active status
        role: Filter by role (admin, staff, user)
        search: Search term for username, email, or name

    Returns:
        UserListResponse: Paginated list of users
    """
    return await list_users_sync(
        page=page,
        page_size=page_size,
        is_active=is_active,
        role=role,
        search=search,
    )


@sync_to_async
def create_user_sync(user_data: UserCreate) -> UserResponse:
    try:
        hashed_password = make_password(user_data.password)

        user = User.objects.create(
            username=user_data.username,
            email=user_data.email,
            name=user_data.name,
            avatar=user_data.avatar,
            password=hashed_password,
            is_staff=user_data.is_staff,
            is_superuser=user_data.is_superuser,
            is_active=user_data.is_active,
        )

        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            name=user.name,
            avatar=user.avatar,
            is_active=user.is_active,
            is_staff=user.is_staff,
            is_superuser=user.is_superuser,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login,
            role=user.get_role(),
        )

    except IntegrityError as e:
        if 'username' in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with that username already exists."
            )
        elif 'email' in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with that email already exists."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database integrity error: {str(e)}"
            )

    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate) -> UserResponse:
    """
    Create a new user.

    Args:
        user_data: User creation data

    Returns:
        UserResponse: Created user

    Raises:
        HTTPException: 409 if username or email already exists
        HTTPException: 400 if validation fails
    """
    return await create_user_sync(user_data)


@sync_to_async
def get_user_sync(user_id: UUID) -> UserResponse:
    try:
        user = User.objects.get(id=user_id)

        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            name=user.name,
            avatar=user.avatar,
            is_active=user.is_active,
            is_staff=user.is_staff,
            is_superuser=user.is_superuser,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login,
            role=user.get_role(),
        )

    except User.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found."
        )


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: UUID) -> UserResponse:
    """
    Get user by ID.

    Args:
        user_id: User UUID

    Returns:
        UserResponse: User details

    Raises:
        HTTPException: 404 if user not found
    """
    return await get_user_sync(user_id)


@sync_to_async
def update_user_sync(user_id: UUID, user_data: UserUpdate) -> UserResponse:
    try:
        user = User.objects.get(id=user_id)

        update_data = user_data.model_dump(exclude_unset=True)

        if 'password' in update_data:
            update_data['password'] = make_password(update_data['password'])

        for field, value in update_data.items():
            setattr(user, field, value)

        user.save()

        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            name=user.name,
            avatar=user.avatar,
            is_active=user.is_active,
            is_staff=user.is_staff,
            is_superuser=user.is_superuser,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login,
            role=user.get_role(),
        )

    except User.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found."
        )

    except IntegrityError as e:
        if 'username' in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with that username already exists."
            )
        elif 'email' in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with that email already exists."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database integrity error: {str(e)}"
            )

    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: UUID, user_data: UserUpdate) -> UserResponse:
    """
    Update existing user.

    Args:
        user_id: User UUID
        user_data: User update data (only provided fields will be updated)

    Returns:
        UserResponse: Updated user

    Raises:
        HTTPException: 404 if user not found
        HTTPException: 409 if username or email conflict
        HTTPException: 400 if validation fails
    """
    return await update_user_sync(user_id, user_data)


@sync_to_async
def delete_user_sync(user_id: UUID) -> None:
    try:
        user = User.objects.get(id=user_id)
        user.delete()

    except User.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found."
        )


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: UUID) -> None:
    """
    Delete user by ID.

    Args:
        user_id: User UUID

    Raises:
        HTTPException: 404 if user not found
    """
    await delete_user_sync(user_id)
