# Tenant business data

Daniyar proactively markets only AI Sales Manager under AI Implementation. See [sales focus](daniyar/SALES-FOCUS.md). The current published mirror is `ai-agent-implementation` 3.1.0; the focused [3.2.0 draft](daniyar/drafts/ai-agent-implementation-3.2.0.json) is outside the active store and must not be published until product-specific commercial terms are approved. The GitHub catalog is the desired single-offer configuration, not proof of deployment. The persistent Hermes store is authoritative at runtime. The v2 skills installer does not touch passports, plugins, CRM or profile instructions.

## Runtime migration

Back up the profile passport store and pause sales processing while editing the active catalog. Preserve the current implementation entry and its hash; remove the retired offer entry and move its files outside the active store. Do not overwrite a newer live implementation passport with this mirror. Review profile instructions, cached session context, pending follow-ups and any guard for obsolete offer references. Preserve customer history; cancel only inappropriate pending sales actions. Verify that resolve lists exactly one offer and that lookup and authority work for implementation before resuming.

Keep the schema while using the passport lookup plugin. For a fresh deployment using the mirror, copy only the implementation offer and schema, then validate and publish:

```sh
STORE=/opt/data/profiles/daniyar/passports
mkdir -p "$STORE/schema" "$STORE/offers"
cp -a tenants/daniyar/passports/offers/ai-agent-implementation "$STORE/offers/"
cp product-passport/passport.schema.json "$STORE/schema/"
python3 tools/adapters/passport-lookup/passport_lookup.py --root "$STORE" --tenant-id daniyar validate --offer-id ai-agent-implementation --version 3.1.0
python3 tools/adapters/passport-lookup/passport_lookup.py --root "$STORE" --tenant-id daniyar publish --offer-id ai-agent-implementation --version 3.1.0
```

Review unresolved items before making promises. After migration, synchronize only active approved files and catalog back to this directory and regenerate MIRROR.sha256 using sha256sum. Do not reintroduce retired offers. Historical Git revisions are not active business data.
