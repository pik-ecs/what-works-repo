from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.abstract_filter import AbstractFilter
from ...models.annotation_filter import AnnotationFilter
from ...models.assignment_filter import AssignmentFilter
from ...models.field_filter import FieldFilter
from ...models.field_filters import FieldFilters
from ...models.http_validation_error import HTTPValidationError
from ...models.import_filter import ImportFilter
from ...models.label_filter_bool import LabelFilterBool
from ...models.label_filter_int import LabelFilterInt
from ...models.label_filter_multi import LabelFilterMulti
from ...models.meta_filter_bool import MetaFilterBool
from ...models.meta_filter_int import MetaFilterInt
from ...models.meta_filter_str import MetaFilterStr
from ...models.query_result import QueryResult
from ...models.sub_query import SubQuery
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    *,
    body: AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters | ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool | MetaFilterInt | MetaFilterStr | SubQuery,
    page: int | Unset = 1,
    limit: int | Unset = 20,
    x_project_id: str,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    headers["x-project-id"] = x_project_id



    

    params: dict[str, Any] = {}

    params["page"] = page

    params["limit"] = limit


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/search/nql/query",
        "params": params,
    }

    
    if isinstance(body, FieldFilter):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, FieldFilters):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, LabelFilterMulti):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, LabelFilterBool):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, LabelFilterInt):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, AssignmentFilter):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, AnnotationFilter):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, AbstractFilter):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, ImportFilter):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, MetaFilterBool):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, MetaFilterInt):
        _kwargs["json"] = body.to_dict()
    elif isinstance(body, MetaFilterStr):
        _kwargs["json"] = body.to_dict()
    else:
        _kwargs["json"] = body.to_dict()


    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> HTTPValidationError | QueryResult | None:
    if response.status_code == 200:
        response_200 = QueryResult.from_dict(response.json())



        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())



        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[HTTPValidationError | QueryResult]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters | ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool | MetaFilterInt | MetaFilterStr | SubQuery,
    page: int | Unset = 1,
    limit: int | Unset = 20,
    x_project_id: str,

) -> Response[HTTPValidationError | QueryResult]:
    """ Nql Query

    Args:
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 20.
        x_project_id (str):
        body (AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters |
            ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool |
            MetaFilterInt | MetaFilterStr | SubQuery):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | QueryResult]
     """


    kwargs = _get_kwargs(
        body=body,
page=page,
limit=limit,
x_project_id=x_project_id,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    body: AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters | ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool | MetaFilterInt | MetaFilterStr | SubQuery,
    page: int | Unset = 1,
    limit: int | Unset = 20,
    x_project_id: str,

) -> HTTPValidationError | QueryResult | None:
    """ Nql Query

    Args:
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 20.
        x_project_id (str):
        body (AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters |
            ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool |
            MetaFilterInt | MetaFilterStr | SubQuery):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | QueryResult
     """


    return sync_detailed(
        client=client,
body=body,
page=page,
limit=limit,
x_project_id=x_project_id,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters | ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool | MetaFilterInt | MetaFilterStr | SubQuery,
    page: int | Unset = 1,
    limit: int | Unset = 20,
    x_project_id: str,

) -> Response[HTTPValidationError | QueryResult]:
    """ Nql Query

    Args:
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 20.
        x_project_id (str):
        body (AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters |
            ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool |
            MetaFilterInt | MetaFilterStr | SubQuery):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[HTTPValidationError | QueryResult]
     """


    kwargs = _get_kwargs(
        body=body,
page=page,
limit=limit,
x_project_id=x_project_id,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    body: AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters | ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool | MetaFilterInt | MetaFilterStr | SubQuery,
    page: int | Unset = 1,
    limit: int | Unset = 20,
    x_project_id: str,

) -> HTTPValidationError | QueryResult | None:
    """ Nql Query

    Args:
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 20.
        x_project_id (str):
        body (AbstractFilter | AnnotationFilter | AssignmentFilter | FieldFilter | FieldFilters |
            ImportFilter | LabelFilterBool | LabelFilterInt | LabelFilterMulti | MetaFilterBool |
            MetaFilterInt | MetaFilterStr | SubQuery):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        HTTPValidationError | QueryResult
     """


    return (await asyncio_detailed(
        client=client,
body=body,
page=page,
limit=limit,
x_project_id=x_project_id,

    )).parsed
