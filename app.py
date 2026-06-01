import json
from enum import Enum, IntEnum, IntFlag
# from prettytable import PrettyTable

class Status(IntEnum):
    Successful = 0
    OrderAlreadyExists = 1
    OrderDoesNotExist = 2
    ContentsEmpty = 3
    NameEmpty = 4
    Cancelled = 5

Errors = [None, "An order with this name already exists.", "An order with this name does not exist.", "Order contents were not provided.", "Please enter a valid name.", "Operation cancelled."]

class Orders:
    with open("orders.json", "r") as f:
        orders: dict[str, list[str]] = json.load(f)

    @classmethod
    def check(cls, name):
        if not name:
            return Status.NameEmpty
        if cls.orders.get(name):
            return Status.OrderAlreadyExists
        else:
            return Status.OrderDoesNotExist

    @classmethod
    def save(cls, file_contents: dict = orders, file: str = "orders.json") -> Status:
        with open(file, 'w') as f:
            json.dump(file_contents, f)
        return Status.Successful

    @classmethod
    def create(cls, name: str, contents: list[str]) -> Status:
        cls.orders.update({name: contents})
        return Status.Successful

    @classmethod
    def read(cls, name: str) -> Status:
        print(cls.orders.get(name))
        return Status.Successful

    @classmethod
    def update(cls, name: str, new_contents: list[str] | None = None, new_name: str | None = None) -> Status:
        if not cls.orders.get(name):
            return Status.OrderDoesNotExist

        if new_contents:
            cls.orders[name] = new_contents

        if new_name:
            if cls.orders.get(new_name):
                return Status.OrderAlreadyExists
            contents = cls.orders.pop(name)
            cls.orders.update({new_name: contents})

        return Status.Successful

    @classmethod
    def delete(cls, name: str) -> Status:
        if not cls.orders.get(name):
            return Status.OrderDoesNotExist
        cls.orders.pop(name)
        return Status.Successful

class Operations(Enum):
    Exit = 0
    Create = 1
    Read = 2
    Update = 3
    Delete = 4
    NotFound = -1

    @classmethod
    def _missing_(cls):
        return cls.NotFound

class Options(IntFlag): # Used in Operations.Update
    Name = 1
    Contents = 2

def main(*, operation = None):
    name: str
    contents: str | list[str]
    status: Status

    if not operation:
        operation = Operations(
            int(input("[1] Create\n[2] Read\n[3] Update\n[4] Delete\n[0] Exit\n$ "))
        )
        while operation == Operations.NotFound:
            operation = Operations(
                int(input("Invalid option, please choose from the list above.\n$ "))
            )

    match operation:
        case Operations.Exit:
            status = Status.Cancelled

        case Operations.Create:
            name = input("What is the name for the order?\n$ ")
            status = Orders.check(name)
            while status != Status.OrderDoesNotExist:
                print(Errors[status])
                name = input("Please enter a name for the order.\n$ ")
                status = Orders.check(name)

            contents: str | list[str] = input("Please list the items you would like, seperated by commas.\n$ ")
            contents = [item.strip() for item in contents.split(",")]
            while len(contents) < 1:
                print("Please enter at least one item.")
                contents: str | list[str] = input("Please list the items you would like, seperated by commas.\n$ ")
                contents = [item.strip() for item in contents.split(",")]

            status = Orders.create(name, contents)

        case Operations.Read:
            name: str = input("What is the name for the order?\n$ ")
            status = Orders.check(name)
            while status != Status.OrderAlreadyExists:
                print(Errors[status])
                name = input("Please enter a name for the order.\n$ ")
                status = Orders.check(name)

            status = Orders.read(name)

        case Operations.Update:
            name: str = input("What is the name for the order?\n$ ")
            status = Orders.check(name)
            while status != Status.OrderAlreadyExists:
                print(Errors[status])
                name = input("Please enter a name for the order.\n$ ")
                status = Orders.check(name)

            option = Options(
                int(input("What would you like to update?\n[1] Name\n[2] Contents\n[3] Both\n[0] Exit\n$ "))
            )

            new_name: str | None = None
            new_contents: str | list[str] | None = None

            if option & Options.Name:
                new_name = input("Please enter a new name for the order.\n$ ")
                status = Orders.check(new_name)
                while status != Status.OrderDoesNotExist:
                    print(Errors[status])
                    new_name = input("Please enter a new name for the order.\n$ ")
                    status = Orders.check(new_name)

            if option & Options.Contents:
                new_contents = input("Please list the items you would like, seperated by commas.\n$ ")
                new_contents = [item.strip() for item in new_contents.split(",")]
                while len(new_contents) < 1:
                    print("Please enter at least one item.")
                    new_contents = input("Please list the items you would like, seperated by commas.\n$ ")
                    new_contents = [item.strip() for item in new_contents.split(",")]

            if option != 0:
                status = Orders.update(name, new_contents, new_name)
            else:
                status = Status.Cancelled

        case Operations.Delete:
            name: str = input("What is the name for the order?\n$ ")
            status = Orders.check(name)
            while status != Status.OrderAlreadyExists:
                print(Errors[status])
                name = input("Please enter a name for the order.\n$ ")
                status = Orders.check(name)

            confirmation = input(f"Are you sure you'd like to delete order \"{name}\"?\n[Y/n]\n$ ")
            if confirmation != "Y":
                status = Status.Cancelled

            status = Orders.delete(name)

    if status != Status.Successful:
        print(Errors[status])
    else:
        Orders.save()

if __name__ == "__main__":
    main()