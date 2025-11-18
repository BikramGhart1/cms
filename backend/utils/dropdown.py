from django.contrib.auth.models import User
from django.db.models.functions import Lower
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.administrator.menu.models import Menu
from apps.administrator.permission_type.models import PermissionType
from apps.administrator.roles.models import Roles
from apps.administrator.templates.models import Templates


class DropdownView(APIView):
    def get(self, request):
        datas = {}

        if request.GET.get("role"):
            datas["roles"] = self.getRoleList()
        # ! default USer
        if request.GET.get("user_role"):
            datas["user_roles"] = self.getUserList()

        #!
        if request.GET.get("role_names"):
            search_term = request.GET.get("query", "")
            datas["role_name"] = self.getRoleName(search_term)

        #! USername
        if request.GET.get("usernames"):
            search_term = request.GET.get("query", "")
            datas["username"] = self.getUserName(search_term)

        if request.GET.get("first_names"):
            search_term = request.GET.get("query", "")
            datas["first_name"] = self.getFirstName(search_term)

        if request.GET.get("last_names"):
            search_term = request.GET.get("query", "")
            datas["last_name"] = self.getLastName(search_term)
        #! Title
        if request.GET.get("titles"):
            search_term = request.GET.get("query", "")
            datas["title"] = self.getTitleName(search_term)

        #! PermissionType
        if request.GET.get("names"):
            search_term = request.GET.get("query", "")
            datas["name"] = self.getPermissionName(search_term)

        if request.GET.get("menus"):
            datas["menus"] = self.getMenus()

        if request.GET.get("roles_for_role"):
            datas["roles"] = self.getRolesForRole()
        if request.GET.get("parent_users"):
            datas["users"] = self.getUserList()

        if request.GET.get("users_by_roles"):
            role_ids = request.GET.get("role_ids[]", [])
            datas["users"] = self.getUserByRole(role_ids)

        if request.GET.get("template"):
            name = request.GET.get("template_name")
            datas["template"] = self.getTemplateByName(name)

        return Response(datas)

    def getRoleList(self):
        roles = Roles.objects.all()
        data = list(roles.values())
        # serializer = RolesSerializer(roles, many=True)
        return data

    # !
    def getRoleName(self, search_term=""):
        if search_term and len(search_term) >= 2:
            role_names = Roles.objects.filter(role_name__icontains=search_term)
            return list(role_names.values("id", "role_name"))
        else:
            role_names = Roles.objects.all()
            return list(role_names.values())

    # !username
    def getUserName(self, search_term=""):
        if search_term and len(search_term) >= 2:
            usernames = User.objects.filter(username__icontains=search_term)
            return list(usernames.values("id", "username"))
        else:
            usernames = User.objects.all()
            return list(usernames.values())

    # ! LAST NAME
    def getLastName(self, search_term=""):
        if search_term and len(search_term) >= 2:
            last_names = User.objects.filter(last_name__icontains=search_term)
            return list(last_names.values("id", "last_name"))
        else:
            last_names = User.objects.all()
            return list(last_names.values())

    #! FirstName
    def getFirstName(self, search_term=""):
        if search_term and len(search_term) >= 2:
            first_names = User.objects.filter(username__icontains=search_term)
            return list(first_names.values("id", "username"))
        else:
            first_names = User.objects.all()
            return list(first_names.values())

    #! Title
    def getTitleName(self, search_term=""):
        if search_term and len(search_term) >= 2:
            titles = Menu.objects.filter(title__icontains=search_term)
            return list(titles.values("id", "title"))
        else:
            titles = Menu.objects.all()
            return list(titles.values())

    #! getPermis
    def getPermissionName(self, search_term=""):
        if search_term and len(search_term) >= 2:
            names = PermissionType.objects.filter(name__icontains=search_term)
            return list(names.values("id", "name"))
        else:
            names = PermissionType.objects.all()
            return list(names.values())

    def getMenus(self):
        menus = Menu.objects.all()
        return list(menus.values())

    def getRolesForRole(self):
        # Fetch roles and their children
        roles = Roles.objects.prefetch_related("children").all()

        def build_hierarchy(role):
            """
            Recursively builds a hierarchy dictionary for roles.
            """
            return {
                "value": role.id,
                "label": role.role_name,
                "children": [build_hierarchy(child) for child in role.children.all()],
            }

        def get_roles_hierarchy():
            """
            Returns the top-level roles with their hierarchy.
            """
            return [build_hierarchy(role) for role in roles.filter(parents__isnull=True)]

        def flatten_roles_hierarchy(roles, depth=0, parent=None):
            """
            Flattens the hierarchical structure into a list with indented labels.
            """
            flattened = []  # Zero-width space for indentation
            for role in roles:
                flattened.append(
                    {
                        "value": role["value"],
                        "label": f"{'↳ ' if depth > 0 else ''}{role['label']}",
                        "name": role["label"],
                        "parent": parent,
                        "depth": depth,
                    }
                )
                if "children" in role and role["children"]:
                    flattened.extend(flatten_roles_hierarchy(role["children"], depth + 1, parent=role["value"]))
            return flattened

        # Build hierarchy and flatten it
        hierarchy = get_roles_hierarchy()
        return flatten_roles_hierarchy(hierarchy)

    def getUserList(self):
        users = User.objects.exclude(username="superadmin").all()
        return list(users.values())

    def getUserByRole(self, role_ids):
        users = User.objects.exclude(username="superadmin").filter(userrole__role_id__in=role_ids)
        return list(users.values())

    def getTemplateByName(self, name):
        template = Templates.objects.filter(is_deleted=False, name=name).first()
        if template:
            return {"name": template.name, "content": template.description}
        return {}
