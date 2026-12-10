"""Types shared across the app's packages."""

from typing import Annotated

from pydantic import BaseModel, StringConstraints


class ClosedModel(BaseModel, extra="forbid", frozen=True):
    """A frozen model that rejects unknown keys."""


type Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9-]*$")]
