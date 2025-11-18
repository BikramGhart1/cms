from rest_framework.exceptions import APIException
from apps.administrator.custom_user.models import CustomUser
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import status
from bs4 import BeautifulSoup

from apps.administrator.templates.models import Templates


def arrange_pagination(context):
    paginator = context["paginator"]
    page_obj = context["page_obj"]
    current_page = page_obj.number
    total_pages = paginator.num_pages
    start_page = max(current_page - 1, 1)
    end_page = min(current_page + 1, total_pages)
    if current_page == 1:
        end_page = min(3, total_pages)
    elif current_page == total_pages:
        start_page = max(total_pages - 2, 1)
    context["page_range"] = range(start_page, end_page + 1)

    return context


def getOrCreateRelated(model, data, lookup_field="id"):
    """
    function to get or create a related model instance.
    Args:
        model (Model): The Django model to work with.
        data (dict | int): The data for the related model. Can be a dictionary or an ID.
        lookup_field (str): The field to lookup when `data` is an ID. Defaults to 'id'.
    Returns:
        Model instance: The related model instance.
    """
    if isinstance(data, dict):
        instance, _ = model.objects.get_or_create(**data)
        return instance
    elif isinstance(data, int):
        try:
            instance = model.objects.get(**{lookup_field: data})
            return instance
        except ObjectDoesNotExist:
            raise ValueError(f"{model.__name__} with {lookup_field}={data} does not exist.")
    raise TypeError(f"Invalid data type for {model.__name__}: {type(data).__name__}. Expected dict or int.")


def get_all_descendants(user):
    descendants = set()
    try:
        children = CustomUser.objects.filter(parents=user)
        for child in children:
            descendants.add(child.user.id)
            descendants.update(get_all_descendants(child.user))

    except CustomUser.DoesNotExist:
        pass

    return descendants


def get_message_from_template(template_name, is_sms=False, context={}):
    """
    :param template_name: name of the template
    :param is_sms: boolean to check if message is for sms or not
    :param context: dictionary of context
    :return: compiled message
    """
    template = Templates.objects.filter(name=template_name, is_deleted=False).first()
    if not template:
        raise APIException("No template found with this name {}".format(template_name), status.HTTP_404_NOT_FOUND)

    message = template.description
    try:
        message = message.format(**context)
        soup = BeautifulSoup(message, "html.parser")

        if is_sms:
            for br in soup.find_all("br"):
                br.replace_with("\n")
            message = soup.get_text()
        else:
            for table in soup.find_all("table"):
                table["style"] = "border: 1px solid black; width:100%; border-collapse: collapse;"

                for th in table.find_all("th"):
                    th["style"] = "border: 1px solid black;"

                for td in table.find_all("td"):
                    existing_style = td.get("style", "")
                    td["style"] = f"border: 1px solid black; {existing_style}".strip()

            message = str(soup)

    except KeyError as e:
        raise APIException("template context invalid {}".format(e), status.HTTP_400_BAD_REQUEST)

    return message
