
"""User instructions for thermoexhume workflows."""


def display_opentopography_api_instructions():
    """Display one-time OpenTopography API key setup instructions."""

    from IPython.display import display, Markdown

    display(Markdown("""
# OpenTopography API Key Setup

**One-time setup required for each user.**

An OpenTopography API key is required to download DEM data.

### Step 1. Create an OpenTopography account

Visit the official OpenTopography portal:

[**Click here to register or log in to OpenTopography**](https://portal.opentopography.org/login)

1. Create an account if you are a new user.
2. Log in to your account.
3. Obtain your API key from your account.

### Step 2. Create the API key text file

Create a text file named:

`api_key_opentopography.txt`

Save it inside:

`src/thermoexhume/data/`

Paste your API key into this file. The file should contain only the API key, without quotation marks or additional text.

### Step 3. Important notes

- This is a one-time setup for each user and local computer.
- Reuse the same file for subsequent DEM downloads.
- Do not upload or share this file on GitHub.
- If your API key becomes invalid, replace it with a valid key.

**After creating the file, proceed to the next notebook cell to verify your API key.**
"""))
