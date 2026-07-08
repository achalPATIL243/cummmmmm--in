from fastapi import FastAPI, Query
from dotenv import load_dotenv
import yaml
import os


app = FastAPI()


# ----------------------------
# Allow CORS
# ----------------------------

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ----------------------------
# Default configuration
# ----------------------------

DEFAULT_CONFIG = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}


# ----------------------------
# Load .env file
# ----------------------------

load_dotenv()


def convert_value(key, value):

    if key in ["port", "workers"]:
        return int(value)

    if key == "debug":
        return str(value).lower() in [
            "true",
            "1",
            "yes",
            "on"
        ]

    return str(value)



@app.get("/effective-config")
def effective_config(
    set: list[str] = Query(default=[])
):

    config = DEFAULT_CONFIG.copy()


    # ----------------------------
    # YAML layer
    # ----------------------------

    try:
        with open(
            "config.development.yaml"
        ) as file:

            yaml_config = yaml.safe_load(file)

            if yaml_config:
                config.update(yaml_config)

    except FileNotFoundError:
        pass



    # ----------------------------
    # .env layer
    # ----------------------------

    env_mapping = {
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key",
        "NUM_WORKERS": "workers"
    }


    for env_key, config_key in env_mapping.items():

        if env_key in os.environ:

            config[config_key] = os.environ[env_key]



    # ----------------------------
    # OS environment variables
    # ----------------------------

    for key, value in os.environ.items():

        if key.startswith("APP_"):

            config_key = key.replace(
                "APP_",
                ""
            ).lower()


            config[config_key] = value



    # ----------------------------
    # CLI query overrides
    # ----------------------------

    for item in set:

        key, value = item.split("=")

        config[key] = value



    # ----------------------------
    # Type conversion
    # ----------------------------

    for key in config:

        config[key] = convert_value(
            key,
            config[key]
        )



    # ----------------------------
    # Hide secret
    # ----------------------------

    config["api_key"] = "****"


    return config