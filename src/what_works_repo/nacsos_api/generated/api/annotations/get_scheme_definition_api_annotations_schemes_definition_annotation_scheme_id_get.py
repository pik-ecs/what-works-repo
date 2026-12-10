from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.annotation_scheme_model import AnnotationSchemeModel
from ...models.annotation_scheme_model_flat import AnnotationSchemeModelFlat
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    annotation_scheme_id: str,
    *,
    flat: bool | Unset = False,
    x_project_id: str,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    headers["x-project-id"] = x_project_id



    

    params: dict[str, Any] = {}

    params["flat"] = flat


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/annotations/schemes/definition/{annotation_scheme_id}".format(annotation_scheme_id=quote(str(annotation_scheme_id), safe=""),),
        "params": params,
    }


    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError | None:
    if response.status_code == 200:
        def _parse_response_200(data: object) -> AnnotationSchemeModel | AnnotationSchemeModelFlat:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_0 = AnnotationSchemeModelFlat.from_dict(data)



                return response_200_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            response_200_type_1 = AnnotationSchemeModel.from_dict(data)



            return response_200_type_1

        response_200 = _parse_response_200(response.json())

        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())



        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    annotation_scheme_id: str,
    *,
    client: AuthenticatedClient,
    flat: bool | Unset = False,
    x_project_id: str,

) -> Response[AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError]:
    """ Get Scheme Definition

     This endpoint returns the detailed definition of an annotation scheme.

    :param annotation_scheme_id: database id of the annotation scheme.
    :param flat: True to get the flattened scheme
    :param permissions:
    :return: a single annotation scheme

    Args:
        annotation_scheme_id (str):
        flat (bool | Unset):  Default: False.
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError]
     """


    kwargs = _get_kwargs(
        annotation_scheme_id=annotation_scheme_id,
flat=flat,
x_project_id=x_project_id,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    annotation_scheme_id: str,
    *,
    client: AuthenticatedClient,
    flat: bool | Unset = False,
    x_project_id: str,

) -> AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError | None:
    """ Get Scheme Definition

     This endpoint returns the detailed definition of an annotation scheme.

    :param annotation_scheme_id: database id of the annotation scheme.
    :param flat: True to get the flattened scheme
    :param permissions:
    :return: a single annotation scheme

    Args:
        annotation_scheme_id (str):
        flat (bool | Unset):  Default: False.
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError
     """


    return sync_detailed(
        annotation_scheme_id=annotation_scheme_id,
client=client,
flat=flat,
x_project_id=x_project_id,

    ).parsed

async def asyncio_detailed(
    annotation_scheme_id: str,
    *,
    client: AuthenticatedClient,
    flat: bool | Unset = False,
    x_project_id: str,

) -> Response[AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError]:
    """ Get Scheme Definition

     This endpoint returns the detailed definition of an annotation scheme.

    :param annotation_scheme_id: database id of the annotation scheme.
    :param flat: True to get the flattened scheme
    :param permissions:
    :return: a single annotation scheme

    Args:
        annotation_scheme_id (str):
        flat (bool | Unset):  Default: False.
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError]
     """


    kwargs = _get_kwargs(
        annotation_scheme_id=annotation_scheme_id,
flat=flat,
x_project_id=x_project_id,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    annotation_scheme_id: str,
    *,
    client: AuthenticatedClient,
    flat: bool | Unset = False,
    x_project_id: str,

) -> AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError | None:
    """ Get Scheme Definition

     This endpoint returns the detailed definition of an annotation scheme.

    :param annotation_scheme_id: database id of the annotation scheme.
    :param flat: True to get the flattened scheme
    :param permissions:
    :return: a single annotation scheme

    Args:
        annotation_scheme_id (str):
        flat (bool | Unset):  Default: False.
        x_project_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AnnotationSchemeModel | AnnotationSchemeModelFlat | HTTPValidationError
     """


    return (await asyncio_detailed(
        annotation_scheme_id=annotation_scheme_id,
client=client,
flat=flat,
x_project_id=x_project_id,

    )).parsed
