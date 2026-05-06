"""
Quick script to create default admin user for demo
Note: This demo app currently has no password verification
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.employee import Employee


async def create_admin_user():
    """Create default admin user"""
    
    # Create async engine
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        # Check if admin already exists
        from sqlalchemy import select
        result = await session.execute(
            select(Employee).where(Employee.employee_email == "admin@eaton.com")
        )
        existing_admin = result.scalar_one_or_none()
        
        if existing_admin:
            print("✅ Admin user already exists!")
            print(f"   Email: admin@eaton.com")
            print(f"   Password: (any)")
            return
        
        # Create admin user
        admin = Employee(
            employee_number="EMP001",
            employee_email="admin@eaton.com",
            employee_name="System Administrator",
            user_type="Admin",
            role_id=1,
            team_id=1,
            location="Global",
            is_active=True
        )
        
        session.add(admin)
        await session.commit()
        
        print("\n🎉 Admin user created successfully!")
        print(f"   Email: admin@eaton.com")
        print(f"   Password: (any password - password verification not implemented in demo)")
        print("\nYou can now login at http://localhost:8000/login.html\n")
    
    await engine.dispose()


if __name__ == "__main__":
    print("\n" + "="*50)
    print("Creating Default Admin User")
    print("="*50 + "\n")
    
    asyncio.run(create_admin_user())
