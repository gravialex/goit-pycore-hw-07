from collections import UserDict
from datetime import datetime, timedelta

# base class
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

# contact's name
class Name(Field):
    def __init__(self, value):
        if not value:
            raise ValueError("Name cannot be empty.")
        super().__init__(value)

# phone number with 10-digit validation.
class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must consist of 10 digits.")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Incorrect date format. Use DD.MM.YYYY")
    
    def __str__(self):
        return self.value.strftime("%d.%m.%Y")

# contact record
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number):
        self.phones.append(Phone(phone_number))

    def remove_phone(self, phone_number):
        phone_to_remove = self.find_phone(phone_number)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            raise ValueError("Phone not found")

    def edit_phone(self, old_number, new_number):
        phone_to_edit = self.find_phone(old_number)
        if phone_to_edit:
            new_phone_obj = Phone(new_number)
            index = self.phones.index(phone_to_edit)
            self.phones[index] = new_phone_obj
        else:
            raise ValueError("Old phone number not found")

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None
    
    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phone_numbers_str = '; '.join(p.value for p in self.phones)
        birthday_str = f", Birthday: {self.birthday}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phone_numbers_str}{birthday_str}"

class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]
        else:
            raise KeyError("Contact not found")

    def get_upcoming_birthdays(self) -> list:
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.data.values():
            if record.birthday:
                original_birthday = record.birthday.value
                birthday_this_year = original_birthday.replace(year=today.year)

                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                
                days_until_birthday = (birthday_this_year - today).days

                if 0 <= days_until_birthday < 7:
                    congratulation_date = birthday_this_year
                    weekday = birthday_this_year.weekday()

                    if weekday == 5:
                        congratulation_date += timedelta(days=2)
                    elif weekday == 6:
                        congratulation_date += timedelta(days=1)
                    
                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                    })
        return upcoming_birthdays

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except KeyError as e:
            return f"Contact {e} not found."
        except IndexError:
            return "Not enough arguments. Please enter a name and/or other data."
        except Exception as e:
            return f"An unexpected error occurred: {e}"
    return inner

@input_error
def parse_input(user_input):
    cmd, *args = user_input.split()
    return cmd.lower(), *args

@input_error
def add_contact(args, book: AddressBook):
    name, phone = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return "Phone number changed."
    else:
        raise KeyError(name)

@input_error
def show_phone(args, book: AddressBook):
    name, = args
    record = book.find(name)
    if record:
        return '; '.join(p.value for p in record.phones)
    else:
        raise KeyError(name)

def show_all(book: AddressBook):
    if not book.data:
        return "Address book is empty."
    return "\n".join(str(record) for record in book.values())

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        return "Birthday added."
    else:
        raise KeyError(name)

@input_error
def show_birthday(args: list, book: AddressBook) -> str:
    """Shows the birthday for a specified contact."""
    name, *_ = args
    record = book.find(name)
    if record:
        if record.birthday:
            return str(record.birthday)
        else:
            return "Birthday not set for this contact."
    else:
        raise KeyError

def birthdays(book: AddressBook) -> str:
    """Shows birthdays occurring in the next week."""
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next week."
    
    result = "Upcoming birthdays:\n"
    for item in upcoming:
        result += f"- {item['name']}: {item['congratulation_date']}\n"
    return result.strip()

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ").strip()
        if not user_input:
            continue

        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Goodbye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            # This handler does not take args from the user input
            print(birthdays(book))
        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()

# example commands to test the bot:
# --- Adding contacts and handling errors ---

# > add John 1234567890
# Contact added.

# > add Jane 0987654321
# Contact added.

# > add Mike
# Invalid command format. Please provide all required arguments.

# > add Kate 1112223333444
# Input error: Phone number must consist of 10 digits.

# > add Kate 1112223333
# Contact added.

# --- Adding a second phone to an existing contact ---

# > add John 5554443333
# Phone added to existing contact.

# # --- Showing contact information ---

# > phone John
# 1234567890; 5554443333

# > phone Alex
# Contact not found.

# > phone
# Invalid command format. Please provide all required arguments.

# # --- Adding and showing birthdays ---

# > add-birthday John 22.08.1990
# Birthday added.

# > add-birthday Jane 25.08.1995
# Birthday added.

# > add-birthday Kate 15.10.1992
# Birthday added.

# > add-birthday Bob 01.01.1990
# Contact not found.

# > add-birthday John 32.12.2000
# Input error: Incorrect date format. Use DD.MM.YYYY

# > show-birthday John
# 22.08.1990

# > show-birthday Mike
# Birthday not set for this contact.

# # --- Changing a phone number ---

# > change John 1234567890 9876543210
# Phone number changed.

# > change John 1111111111 2222222222
# Input error: Old phone number not found.

# # --- Showing all contacts ---

# > all
# Contact: John, phones: 9876543210; 5554443333, birthday: 22.08.1990
# Contact: Jane, phones: 0987654321, birthday: 25.08.1995
# Contact: Kate, phones: 1112223333, birthday: 15.10.1992

# --- Checking for upcoming birthdays ---
# (Assuming today is 20.08.2026)
# John's birthday is on Saturday 22.08, so he is congratulated on Monday 24.08.
# Jane's birthday is on Tuesday 25.08, which is within 7 days.
# Kate's birthday is in October, so she is not listed.

# > birthdays
# Upcoming birthdays:
# - John: 24.08.2026
# - Jane: 25.08.2026

# # --- Using an invalid command and exiting ---

# > delete John
# Invalid command.

# > exit
# Goodbye!