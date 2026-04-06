from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

from .models import Food, Request, User
from .serializers import FoodSerializer, RequestSerializer


# ============================
# AUTH APIs
# ============================

@api_view(['POST'])
def register(request):
    data = request.data

    if not data.get('username') or not data.get('password'):
        return Response({"error": "username and password required"})

    user = User.objects.create_user(
        username=data.get('username'),
        password=data.get('password'),
        role=data.get('role'),
        location=data.get('location')
    )

    return Response({"message": "User created"})


@api_view(['POST'])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user is None:
        return Response({"error": "Invalid credentials"})

    refresh = RefreshToken.for_user(user)

    return Response({
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "role": user.role
    })


# ============================
# FOOD APIs
# ============================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_food(request):
    if request.user.role != 'donor':
        return Response({"error": "Only donors can create food"})

    serializer = FoodSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(donor=request.user)
        return Response({"message": "Food created", "data": serializer.data})

    return Response(serializer.errors)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_food(request):
    location = request.GET.get('location')

    if location:
        food = Food.objects.filter(location__icontains=location, status='available')
    else:
        food = Food.objects.filter(status='available')

    serializer = FoodSerializer(food, many=True)
    return Response(serializer.data)


# ============================
# REQUEST APIs
# ============================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_food(request):
    if request.user.role != 'ngo':
        return Response({"error": "Only NGOs can request food"})

    serializer = RequestSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(ngo=request.user)
        return Response({"message": "Request sent", "data": serializer.data})

    return Response(serializer.errors)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_request(request):
    if request.user.role != 'donor':
        return Response({"error": "Only donors can accept requests"})

    request_id = request.data.get('request_id')

    if not request_id:
        return Response({"error": "request_id required"})

    try:
        req = Request.objects.get(id=request_id)

        if req.status != 'pending':
            return Response({"error": "Already processed"})

        # Ownership check
        if req.food.donor != request.user:
            return Response({"error": "Not your food"})

        req.status = 'accepted'
        req.save()

        food = req.food
        food.status = 'requested'
        food.save()

        return Response({"message": "Request accepted"})

    except Request.DoesNotExist:
        return Response({"error": "Request not found"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_picked(request):
    if request.user.role != 'ngo':
        return Response({"error": "Only NGOs can pick food"})

    request_id = request.data.get('request_id')

    if not request_id:
        return Response({"error": "request_id required"})

    try:
        req = Request.objects.get(id=request_id)

        if req.ngo != request.user:
            return Response({"error": "Not your request"})

        req.status = 'completed'
        req.save()

        food = req.food
        food.status = 'picked'
        food.save()

        return Response({"message": "Food picked"})

    except Request.DoesNotExist:
        return Response({"error": "Request not found"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_donation(request):
    if request.user.role != 'donor':
        return Response({"error": "Only donors can complete donation"})

    food_id = request.data.get('food_id')

    if not food_id:
        return Response({"error": "food_id required"})

    try:
        food = Food.objects.get(id=food_id)

        if food.donor != request.user:
            return Response({"error": "Not your food"})

        food.status = 'completed'
        food.save()

        return Response({"message": "Donation completed"})

    except Food.DoesNotExist:
        return Response({"error": "Food not found"})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_requests(request):
    
    if request.user.role == 'ngo':
        # NGO sees their requests
        requests = Request.objects.filter(ngo=request.user)

    elif request.user.role == 'donor':
        # Donor sees requests for their food
        requests = Request.objects.filter(food__donor=request.user)

    else:
        return Response({"error": "Invalid role"})

    data = []

    for r in requests:
        data.append({
            "id": r.id,
            "food_title": r.food.title,
            "status": r.status,
            "food_id": r.food.id
        })

    return Response(data)