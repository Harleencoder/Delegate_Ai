from database import contacts_collection
from config import gemini_client, GEMINI_MODEL
from google.genai import types

import datetime
import re


# =========================================
# CONTACT NORMALIZATION
# =========================================

def normalize_name(name):
    return " ".join(name.strip().lower().split())


def normalize_phone(phone):

    phone = re.sub(r"[\s\-()]", "", str(phone))

    if phone.startswith("00"):
        phone = "+" + phone[2:]

    elif re.fullmatch(r"[0-9]{10}", phone):
        phone = "+91" + phone

    elif re.fullmatch(r"91[0-9]{10}", phone):
        phone = "+" + phone

    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", phone):
        raise ValueError(
            "Please provide a valid phone number "
            "with its country code."
        )

    return phone


def get_phone(contact):
    return contact.get("phone_no") or contact.get("phone", "")


# =========================================
# SAVE CONTACT
# =========================================

def save_contact(contact):

    name = normalize_name(contact.get("name", ""))

    if not name:
        return "Please provide a contact name."

    try:
        phone = normalize_phone(
            contact.get("phone_no") or contact.get("phone", "")
        )

    except ValueError as error:
        return str(error)

    existing = contacts_collection.find_one({
        "name": name
    })

    if existing:
        return (
            f"A contact named **{name.title()}** already exists. "
            "Please update the existing contact instead."
        )

    existing_phone = contacts_collection.find_one({
        "$or": [
            {"phone_no": phone},
            {"phone": phone}
        ]
    })

    if existing_phone:
        return "This phone number is already saved."

    document = {
        "name": name,
        "phone_no": phone,
        "created_at": datetime.datetime.now()
    }

    contacts_collection.insert_one(document)

    return (
        "**Contact Saved Successfully**\n\n"
        f"**Name:** {name.title()}\n\n"
        f"**Phone:** {phone}"
    )


# =========================================
# UPDATE CONTACT
# =========================================

def update_contact(name, updated_fields):

    name = normalize_name(name)

    contact = contacts_collection.find_one({
        "name": name
    })

    if not contact:
        return f"No contact found named **{name.title()}**."

    fields = {}

    try:

        if "phone" in updated_fields:
            fields["phone_no"] = normalize_phone(
                updated_fields["phone"]
            )

        elif "phone_no" in updated_fields:
            fields["phone_no"] = normalize_phone(
                updated_fields["phone_no"]
            )

        if "name" in updated_fields:

            new_name = normalize_name(
                updated_fields["name"]
            )

            if not new_name:
                return "Contact name cannot be empty."

            duplicate = contacts_collection.find_one({
                "name": new_name,
                "_id": {"$ne": contact["_id"]}
            })

            if duplicate:
                return "A contact with this name already exists."

            fields["name"] = new_name

        if "email" in updated_fields:
            fields["email"] = updated_fields["email"].strip()

    except ValueError as error:
        return str(error)

    if not fields:
        return "Please specify the information to update."

    if "phone_no" in fields:

        duplicate_phone = contacts_collection.find_one({
            "phone_no": fields["phone_no"],
            "_id": {"$ne": contact["_id"]}
        })

        if duplicate_phone:
            return "This phone number belongs to another contact."

    update_document = {
        "$set": fields
    }

    if "phone_no" in fields:
        update_document["$unset"] = {
            "phone": ""
        }

    result = contacts_collection.update_one(
        {"_id": contact["_id"]},
        update_document
    )

    if result.modified_count > 0:

        output = "**Contact Updated Successfully**\n\n"

        for key, value in fields.items():

            label = key.replace("_", " ").title()

            output += f"**{label}:** {value}\n\n"

        return output

    return "The contact already contains this information."


# =========================================
# DELETE CONTACT
# =========================================

def delete_contact(name, phone):

    name = normalize_name(name)

    try:
        phone = normalize_phone(phone)

    except ValueError as error:
        return str(error)

    contact = contacts_collection.find_one({
        "name": name
    })

    if not contact:
        return "Contact not found."

    try:
        saved_phone = normalize_phone(
            get_phone(contact)
        )

    except ValueError:
        return "The saved phone number requires verification."

    if saved_phone != phone:
        return "The phone number does not match the contact."

    result = contacts_collection.delete_one({
        "_id": contact["_id"]
    })

    if result.deleted_count:

        return (
            "**Contact Deleted Successfully**\n\n"
            f"**Name:** {name.title()}"
        )

    return "Contact could not be deleted."


# =========================================
# LIST CONTACTS
# =========================================

def list_contact():

    contacts = list(
        contacts_collection.find().sort("name", 1)
    )

    if not contacts:
        return "No contacts found."

    output = "**Your Contacts**\n\n"

    for index, contact in enumerate(contacts, start=1):

        output += (
            f"**{index}. "
            f"{contact.get('name', 'Unknown').title()}**\n\n"
            f"**Phone:** {get_phone(contact)}\n\n"
        )

        if contact.get("email"):
            output += f"**Email:** {contact['email']}\n\n"

        output += "---\n\n"

    return output


# =========================================
# SEARCH CONTACT
# =========================================

def search_contact(query):

    query = query.strip()

    if not query:
        return "Please provide a name or phone number."

    pattern = re.escape(query)

    contacts = list(contacts_collection.find({
        "$or": [
            {
                "name": {
                    "$regex": pattern,
                    "$options": "i"
                }
            },
            {
                "phone_no": {
                    "$regex": pattern
                }
            },
            {
                "phone": {
                    "$regex": pattern
                }
            }
        ]
    }))

    if not contacts:
        return f"No contacts found matching **{query}**."

    output = f"**{len(contacts)} Contact(s) Found**\n\n"

    for contact in contacts:

        output += (
            f"**Name:** {contact.get('name', '').title()}\n\n"
            f"**Phone:** {get_phone(contact)}\n\n"
            "---\n\n"
        )

    return output


# =========================================
# GEMINI FUNCTION DECLARATIONS
# =========================================

tools = types.Tool(

    function_declarations=[

        types.FunctionDeclaration(
            name="save_contact",
            description="Save a new contact.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string"
                    },
                    "phone": {
                        "type": "string"
                    }
                },
                "required": ["name", "phone"]
            }
        ),

        types.FunctionDeclaration(
            name="update_contact",
            description="Update an existing contact.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string"
                    },
                    "updated_fields": {
                        "type": "object",
                        "properties": {
                            "name": {
                                "type": "string"
                            },
                            "phone": {
                                "type": "string"
                            },
                            "email": {
                                "type": "string"
                            }
                        }
                    }
                },
                "required": ["name", "updated_fields"]
            }
        ),

        types.FunctionDeclaration(
            name="delete_contact",
            description=(
                "Delete a contact only when the user "
                "explicitly requests deletion and provides "
                "both the name and phone number."
            ),
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string"
                    },
                    "phone": {
                        "type": "string"
                    }
                },
                "required": ["name", "phone"]
            }
        ),

        types.FunctionDeclaration(
            name="list_contact",
            description="Display all saved contacts.",
            parameters_json_schema={
                "type": "object",
                "properties": {}
            }
        ),

        types.FunctionDeclaration(
            name="search_contact",
            description="Search contacts by name or phone.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string"
                    }
                },
                "required": ["query"]
            }
        )
    ]
)


# =========================================
# MARINE CONTACT AI AGENT
# =========================================

def agentic_contacts(input_list):

    user_text = input_list[-1]["content"]

    response = gemini_client.models.generate_content(

        model=GEMINI_MODEL,

        contents=user_text,

        config=types.GenerateContentConfig(

            system_instruction=(
                "You are Marine Contact Intelligence, "
                "a professional contact management assistant. "
                "Help users save, search, list, update and "
                "delete contacts. Never invent names or "
                "phone numbers. Ask for missing information. "
                "Only modify contacts when explicitly requested."
            ),

            tools=[tools],

            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )
    )

    if not response.function_calls:

        return (
            response.text
            or "Please provide more information."
        )

    function_call = response.function_calls[0]

    function_name = function_call.name

    arguments = dict(function_call.args or {})

    print("FUNCTION CHOSEN:", function_name)

    if function_name == "save_contact":

        return save_contact(arguments)

    elif function_name == "update_contact":

        return update_contact(
            name=arguments["name"],
            updated_fields=arguments["updated_fields"]
        )

    elif function_name == "delete_contact":

        return delete_contact(
            name=arguments["name"],
            phone=arguments["phone"]
        )

    elif function_name == "list_contact":

        return list_contact()

    elif function_name == "search_contact":

        return search_contact(
            query=arguments["query"]
        )

    return "Sorry, I could not process your request."