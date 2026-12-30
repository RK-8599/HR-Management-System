from .policies import has_team, profile_for


def navigation(request):
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {}
    return {"nav_profile": profile_for(user), "nav_team": has_team(user),
            "nav_hr": user.has_perm("core.view_employee")}
