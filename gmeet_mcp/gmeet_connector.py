import os.path
from mcp.server.fastmcp import FastMCP
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/calendar"]

# This function will handle the OAuth 2.0 authentication flow.
def get_credentials():
    """Gets valid user credentials for the Google API."""
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # IMPORTANT: You must have a 'credentials.json' file downloaded from
            # your Google Cloud project for this to work.
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return creds


def register_tools(mcp: FastMCP):
    """Registers Google Meet tools with the MCP server."""

    @mcp.tool()
    def create_meeting(
        summary: str,
        attendees: list[str],
        start_time: str,
        end_time: str,
        description: str = "Created by MCP",
        timezone: str = "UTC",
    ) -> dict:
        """
        Creates a new event in Google Calendar with a Google Meet link.

        Args:
            summary: The title or summary of the meeting.
            attendees: A list of email addresses for the attendees.
            start_time: The start time of the meeting in ISO format (e.g., '2025-10-28T09:00:00Z').
            end_time: The end time of the meeting in ISO format (e.g., '2025-10-28T10:00:00Z').
            description: A description of the meeting.
            timezone: The timezone for the meeting (e.g., 'America/Los_Angeles', 'Asia/Kolkata').
        """
        try:
            creds = get_credentials()
            service = build("calendar", "v3", credentials=creds)

            event = {
                "summary": summary,
                "description": description,
                "start": {
                    "dateTime": start_time,
                    "timeZone": timezone,
                },
                "end": {
                    "dateTime": end_time,
                    "timeZone": timezone,
                },
                "attendees": [{"email": email} for email in attendees],
                # This part is crucial for creating the Google Meet link
                "conferenceData": {
                    "createRequest": {
                        "requestId": f"mcp-meeting-{summary}",
                        "conferenceSolutionKey": {"type": "hangoutsMeet"},
                    }
                },
            }

            created_event = (
                service.events()
                .insert(calendarId="primary", body=event, conferenceDataVersion=1)
                .execute()
            )
            
            return {
                "status": "success",
                "meeting_link": created_event.get("hangoutLink"),
                "event_id": created_event.get("id"),
                "html_link": created_event.get("htmlLink"),
            }

        except HttpError as error:
            return {"status": "error", "message": f"An error occurred: {error}"}
        except FileNotFoundError:
            return {"status": "error", "message": "credentials.json not found. Please follow authentication steps."}