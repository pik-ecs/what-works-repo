from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.assignment_scope_model import AssignmentScopeModel
from ...models.http_validation_error import HTTPValidationError
from typing import cast



def _get_kwargs(
    assignment_scope_id: str,
    *,
    x_project_id: str,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    headers["x-project-id"] = x_project_id



    

    

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/annotations/assignments/scope/{assignment_scope_id}".format(assignment_scope_id=quote(str(assignment_scope_id), safe=""),),
    }


    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> AssignmentScopeModel | None | HTTPValidationError | None:
    if response.status_code == 200:
        def _parse_response_200(data: object) -> AssignmentScopeModel | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_0 = AssignmentScopeModel.from_dict(data)



                return response_200_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AssignmentScopeModel | None, data)

        response_200 = _parse_response_200(response.json())

        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())



        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[AssignmentScopeModel | None | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    assignment_scope_id: str,
    *,
    client: AuthenticatedClient,
    x_project_id: str,

) -> Response[AssignmentScopeModel | None | HTTPValidationError]:
    """ Get Assignment Scope

    Args:
        assignment_scope_id (str):
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AssignmentScopeModel | None | HTTPValidationError]
     """


    kwargs = _get_kwargs(
        assignment_scope_id=assignment_scope_id,
x_project_id=x_project_id,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    assignment_scope_id: str,
    *,
    client: AuthenticatedClient,
    x_project_id: str,

) -> AssignmentScopeModel | None | HTTPValidationError | None:
    """ Get Assignment Scope

    Args:
        assignment_scope_id (str):
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AssignmentScopeModel | None | HTTPValidationError
     """


    return sync_detailed(
        assignment_scope_id=assignment_scope_id,
client=client,
x_project_id=x_project_id,

    ).parsed

async def asyncio_detailed(
    assignment_scope_id: str,
    *,
    client: AuthenticatedClient,
    x_project_id: str,

) -> Response[AssignmentScopeModel | None | HTTPValidationError]:
    """ Get Assignment Scope

    Args:
        assignment_scope_id (str):
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AssignmentScopeModel | None | HTTPValidationError]
     """


    kwargs = _get_kwargs(
        assignment_scope_id=assignment_scope_id,
x_project_id=x_project_id,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    assignment_scope_id: str,
    *,
    client: AuthenticatedClient,
    x_project_id: str,

) -> AssignmentScopeModel | None | HTTPValidationError | None:
    """ Get Assignment Scope

    Args:
        assignment_scope_id (str):
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AssignmentScopeModel | None | HTTPValidationError
     """


    return (await asyncio_detailed(
        assignment_scope_id=assignment_scope_id,
client=client,
x_project_id=x_project_id,

    )).parsed
