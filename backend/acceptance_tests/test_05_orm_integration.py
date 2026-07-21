import asyncio

from sqlalchemy import select

from app.db.database import db_manager
from app.models.reference.document_type import DocumentType


async def main():
    print("=" * 60)
    print("Acceptance Test 5 - ORM Integration")
    print("=" * 60)

    await db_manager.startup()

    Session = db_manager.get_session()

    async with Session() as session:

        print("✓ Connected to PostgreSQL")

        # ----------------------------
        # CREATE
        # ----------------------------
        doc = DocumentType(
            name="ACCEPTANCE_TEST",
            description="Temporary validation record"
        )

        session.add(doc)
        await session.commit()
        await session.refresh(doc)

        print(f"✓ Created record")
        print(f"  UUID : {doc.id}")
        print(f"  created_at : {doc.created_at}")

        # ----------------------------
        # READ
        # ----------------------------
        result = await session.execute(
            select(DocumentType).where(
                DocumentType.id == doc.id
            )
        )

        loaded = result.scalar_one()

        assert loaded.name == "ACCEPTANCE_TEST"

        print("✓ Read successful")

        # ----------------------------
        # UPDATE
        # ----------------------------
        loaded.description = "Updated during acceptance"

        await session.commit()

        print("✓ Update successful")

        # ----------------------------
        # SOFT DELETE
        # ----------------------------
        loaded.is_active = False

        await session.commit()

        print("✓ Soft delete successful")

        # ----------------------------
        # VERIFY
        # ----------------------------
        await session.refresh(loaded)

        assert loaded.is_active is False

        print("✓ Verification successful")

        # ----------------------------
        # CLEANUP
        # ----------------------------
        await session.delete(loaded)

        await session.commit()

        print("✓ Cleanup successful")

    await db_manager.shutdown()

    print()
    print("=" * 60)
    print("🎉 ACCEPTANCE TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())