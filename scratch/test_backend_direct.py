import sys
import os
import asyncio

sys.path.append(r"c:\Users\WAZIR AMMAR HAIDER\Desktop\8Th Semester\WSN\Project")

from backend.main import coordinator, InitConfig, start_sim

async def run_direct_test():
    print("Testing coordinator.trigger_ambulance directly...")
    try:
        config = InitConfig(routing_mode="ai", bg_vehicle_count=40)
        print("Config created:", config)
        
        # Test start_sim
        res = await start_sim(config)
        print("start_sim response:", res)
    except Exception as e:
        import traceback
        print("Exception caught:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_direct_test())
