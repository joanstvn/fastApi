from src.models import storage
from src.models.model import TraineeModel, TraineeUpdateModel


def helper_trainee(trainee: dict) -> dict:
    return {
        "id": trainee["id"],
        "document": trainee["document"],
        "firstname": trainee["firstname"],
        "lastname": trainee["lastname"],
        "email": trainee["email"],
        "age": trainee["age"],
        "program": trainee["program"],
        "record_number": trainee["record_number"],
    }


def create_trainee(trainee: TraineeModel):
    trainee_dict = trainee.model_dump(mode="json")
    return helper_trainee(storage.insert(trainee_dict))

def get_all_trainees():
    return [helper_trainee(trainee) for trainee in storage.get_all()]

def get_trainee_by_id(trainee_id: str):
    trainee = storage.get_by_id(trainee_id)
    return helper_trainee(trainee) if trainee else None


def update_trainee(trainee_id: str, data: TraineeUpdateModel):
    data_update = {
        k: v for k, v in data.model_dump(mode="json").items() if v is not None
    }
    if not data_update:
        return None

    trainee_updated = storage.update(trainee_id, data_update)
    return helper_trainee(trainee_updated) if trainee_updated else None


def delete_trainee(trainee_id: str):
    return storage.delete(trainee_id)
