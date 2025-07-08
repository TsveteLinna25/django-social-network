from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import User, Post, Follow
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import json


def index(request):
    posts = Post.objects.all().order_by("-timestamp")
    paginator = Paginator(posts, 10)  # 10 поста на страница

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "network/index.html", {
        "page_obj": page_obj
    })

def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")

@login_required
def new_post(request):
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if content:
            Post.objects.create(user=request.user, content=content)
            messages.success(request, "Your post was published successfully!")
        else:
            messages.error(request, "Post content cannot be empty.")
    else:
        messages.error(request, "Invalid request method.")
    return redirect("index")

@login_required
def following(request):
    return render(request, "network/following.html")  

@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)

    # Списък от постовете на потребителя
    posts = Post.objects.filter(user=profile_user).order_by("-timestamp")
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Проверка дали текущият потребител го следва
    is_following = Follow.objects.filter(follower=request.user, followed=profile_user).exists()

    # Брой последователи и последвани
    followers_count = Follow.objects.filter(followed=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()

    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "page_obj": page_obj,
        "is_following": is_following,
        "followers_count": followers_count,
        "following_count": following_count
    })

@login_required
def follow_toggle(request, username):
    profile_user = get_object_or_404(User, username=username)
    if profile_user == request.user:
        messages.warning(request, "You cannot follow yourself.")
        return redirect("profile", username=username)

    follow_obj, created = Follow.objects.get_or_create(follower=request.user, followed=profile_user)

    if created:
        messages.success(request, f"You are now following {username}.")
    else:
        follow_obj.delete()
        messages.info(request, f"You unfollowed {username}.")

    return redirect("profile", username=username)


@login_required
def following_view(request):
    # Взимаме всички потребители, които текущият потребител следва
    followed_users = Follow.objects.filter(follower=request.user).values_list("followed", flat=True)

    # Взимаме постове само от тези потребители
    posts = Post.objects.filter(user__in=followed_users).order_by("-timestamp")

    # Пагинация
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "network/following.html", {
        "page_obj": page_obj
    })

@login_required
@csrf_exempt
def like_post(request, post_id):
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    if request.method == "PUT":
        if request.user in post.liked_by.all():
            post.liked_by.remove(request.user)
            liked = False
        else:
            post.liked_by.add(request.user)
            liked = True

        return JsonResponse({
            "liked": liked,
            "likes": post.liked_by.count()
        })
    else:
        return JsonResponse({"error": "PUT request required."}, status=400)


@csrf_exempt
@login_required
def edit_post(request, post_id):
    if request.method != "PUT":
        return JsonResponse({"error": "PUT request required."}, status=400)

    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    if post.user != request.user:
         return JsonResponse({"error": "You do not have permission to edit this post."}, status=403)

    data = json.loads(request.body)
    new_content = data.get("content", "").strip()

    if new_content == "":
        return JsonResponse({"error": "Content cannot be empty."}, status=400)

    post.content = new_content
    post.save()
    return JsonResponse({"message": "Post updated successfully.", "content": post.content})