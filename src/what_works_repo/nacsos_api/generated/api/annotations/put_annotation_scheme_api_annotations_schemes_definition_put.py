from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.annotation_scheme_model import AnnotationSchemeModel
from ...models.http_validation_error import HTTPValidationError
from typing import cast



def _get_kwargs(
    *,
    body: AnnotationSchemeModel,
    x_project_id: str,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    headers["x-project-id"] = x_project_id



    

    

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/api/annotations/schemes/definition/",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> HTTPValidationError | str | None:
    if response.status_code == 200:
        response_200 = cast(str, response.json())
        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())



        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[HTTPValidationError | str]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: AnnotationSchemeModel,
    x_project_id: str,

) -> Response[HTTPValidationError | str]:
    """ Put Annotation Scheme

    Args:
        x_project_id (str):
        body (AnnotationSchemeModel): Corresponds to db.models.annotations.AnnotationScheme

            AnnotationScheme defines the annotation scheme for a particular project.
            Each project may have multiple AnnotationSchemes,
            but projects cannot share the same scheme. In case they are technically the same,
            the user would have to create a new copy of that scheme for a different project.

            The actual annotation scheme is defined as a list of labels (see
            schemas.annotations.AnnotationSchemeLabel).
            The other fields pose as meta-data.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | str]
     """


    kwargs = _get_kwargs(
        body=body,
x_project_id=x_project_id,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    body: AnnotationSchemeModel,
    x_project_id: str,

) -> HTTPValidationError | str | None:
    """ Put Annotation Scheme

    Args:
        x_project_id (str):
        body (AnnotationSchemeModel): Corresponds to db.models.annotations.AnnotationScheme

            AnnotationScheme defines the annotation scheme for a particular project.
            Each project may have multiple AnnotationSchemes,
            but projects cannot share the same scheme. In case they are technically the same,
            the user would have to create a new copy of that scheme for a different project.

            The actual annotation scheme is defined as a list of labels (see
            schemas.annotations.AnnotationSchemeLabel).
            The other fields pose as meta-data.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | str
     """


    return sync_detailed(
        client=client,
body=body,
x_project_id=x_project_id,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: AnnotationSchemeModel,
    x_project_id: str,

) -> Response[HTTPValidationError | str]:
    """ Put Annotation Scheme

    Args:
        x_project_id (str):
        body (AnnotationSchemeModel): Corresponds to db.models.annotations.AnnotationScheme

            AnnotationScheme defines the annotation scheme for a particular project.
            Each project may have multiple AnnotationSchemes,
            but projects cannot share the same scheme. In case they are technically the same,
            the user would have to create a new copy of that scheme for a different project.

            The actual annotation scheme is defined as a list of labels (see
            schemas.annotations.AnnotationSchemeLabel).
            The other fields pose as meta-data.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | str]
     """


    kwargs = _get_kwargs(
        body=body,
x_project_id=x_project_id,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    body: AnnotationSchemeModel,
    x_project_id: str,

) -> HTTPValidationError | str | None:
    """ Put Annotation Scheme

    Args:
        x_project_id (str):
        body (AnnotationSchemeModel): Corresponds to db.models.annotations.AnnotationScheme

            AnnotationScheme defines the annotation scheme for a particular project.
            Each project may have multiple AnnotationSchemes,
            but projects cannot share the same scheme. In case they are technically the same,
            the user would have to create a new copy of that scheme for a different project.

            The actual annotation scheme is defined as a list of labels (see
            schemas.annotations.AnnotationSchemeLabel).
            The other fields pose as meta-data.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | str
     """


    return (await asyncio_detailed(
        client=client,
body=body,
x_project_id=x_project_id,

    )).parsed
