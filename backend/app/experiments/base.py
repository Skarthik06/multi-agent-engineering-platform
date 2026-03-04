from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseExperiment(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    async def setup(self) -> None:
        """Prepare the environment for the experiment."""
        pass

    @abstractmethod
    async def run(self) -> Any:
        """Execute the experiment logic."""
        pass

    @abstractmethod
    async def evaluate(self, result: Any) -> Dict[str, Any]:
        """Evaluate the result and return metrics."""
        pass

    @abstractmethod
    async def cleanup(self) -> None:
        """Clean up resources after the experiment."""
        pass

    async def execute(self) -> Dict[str, Any]:
        """Run the full experiment lifecycle."""
        print(f"Starting experiment: {self.name}")
        try:
            await self.setup()
            result = await self.run()
            metrics = await self.evaluate(result)
            return {
                "experiment": self.name,
                "status": "success",
                "metrics": metrics
            }
        except Exception as e:
            print(f"Experiment failed: {e}")
            return {
                "experiment": self.name,
                "status": "failed",
                "error": str(e)
            }
        finally:
            await self.cleanup()
