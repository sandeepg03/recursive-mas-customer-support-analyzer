"""FastAPI routes for the RecursiveMAS Customer Support Ticket Analyzer."""

import logging

from fastapi import APIRouter, HTTPException

from models.schemas import TicketInput, ComparisonResponse
from traditional.traditional_workflow import TraditionalWorkflow
from recursive.root_agent import RecursiveWorkflow

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/analyze",
    response_model=ComparisonResponse,
    summary="Analyze a support ticket",
    description=(
        "Analyzes a customer support ticket using both Traditional MAS and "
        "RecursiveMAS workflows, returning results and comparative metrics."
    ),
)
async def analyze_ticket(input_data: TicketInput) -> ComparisonResponse:
    """Analyze a customer support ticket with both workflow architectures.

    Args:
        input_data: The ticket input containing the ticket text.

    Returns:
        ComparisonResponse with results and metrics from both workflows.
    """
    ticket = input_data.ticket.strip()
    if not ticket:
        raise HTTPException(status_code=400, detail="Ticket text cannot be empty.")

    logger.info("Received ticket for analysis (%d chars)", len(ticket))

    try:
        # Run Traditional MAS
        logger.info("Running Traditional MAS workflow...")
        traditional_workflow = TraditionalWorkflow()
        traditional_result = traditional_workflow.run(ticket)
    except Exception as e:
        logger.error("Traditional workflow failed: %s", e)
        raise HTTPException(
            status_code=500,
            detail=f"Traditional workflow failed: {str(e)}",
        )

    try:
        # Run RecursiveMAS
        logger.info("Running RecursiveMAS workflow...")
        recursive_workflow = RecursiveWorkflow()
        recursive_result = recursive_workflow.run(ticket)
    except Exception as e:
        logger.error("Recursive workflow failed: %s", e)
        raise HTTPException(
            status_code=500,
            detail=f"Recursive workflow failed: {str(e)}",
        )

    logger.info("Analysis complete. Traditional: %.4fs, Recursive: %.4fs",
                traditional_result.metrics.time, recursive_result.metrics.time)

    return ComparisonResponse(
        traditional=traditional_result,
        recursive=recursive_result,
    )
