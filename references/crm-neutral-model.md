# CRM-neutral operating model

This plugin treats CRM concepts semantically rather than relying on vendor object or field names.

## Canonical entities

| Canonical entity | Typical meanings |
| --- | --- |
| Organization | Account, company, customer, household, partner, or prospect organization |
| Person | Contact, buyer, stakeholder, prospect, or individual customer |
| Lead | Unqualified or pre-opportunity prospect record |
| Opportunity | Deal, potential sale, renewal, or other revenue event |
| Activity | Email, call, meeting, task, note, message, or logged interaction |
| Product | Product, service, SKU, offering, line item, or solution |
| Service record | Case, ticket, issue, incident, or success-plan item |
| User or team | Owner, seller, SDR, manager, queue, or territory team |
| Knowledge item | Internal document, playbook, policy, proposal, or answer source |

Providers may use custom objects, pipelines, stages, currencies, fiscal calendars, relationship labels, and required fields. Resolve these from available schemas and record metadata; never guess a field solely from a familiar label.

## Capability negotiation

Before retrieval or mutation, determine which connected tools can search, read, create, update, assign, send, or schedule. Prefer structured CRM data for record facts and use communications or documents only when authorized and relevant. When a capability is absent, continue with supplied files or exports if the requested outcome remains possible; otherwise state the precise missing capability.

## Evidence and freshness

Keep observed facts, derived conclusions, and missing information distinct. Anchor consequential claims to record identifiers, field values, timestamps, or named source items. Treat stale records, missing activity capture, and partial access as uncertainty rather than negative evidence.

## Mutation safety

Analysis and drafts are read-only. Before changing records, assigning ownership, sending messages, or creating calendar events, present the exact proposed action and obtain confirmation unless the user already authorized that exact action in the current request. Re-read targets when practical, preserve native identifiers, avoid duplicate activities, and report partial failures without retry loops.

## Research basis

The canonical model reflects common entities and relationships documented by major CRM platforms:

- [Salesforce standard objects](https://developer.salesforce.com/docs/atlas.en-us.object_reference.meta/object_reference/sforce_api_objects_list.htm)
- [HubSpot CRM object model](https://developers.hubspot.com/docs/api-reference/latest/crm/understanding-the-crm)
- [Dynamics 365 Sales overview](https://learn.microsoft.com/en-us/dynamics365/sales/overview)
- [Pipedrive API reference](https://developers.pipedrive.com/docs/api/v1)

The workflow signals also reflect documented vendor practices such as reviewing stage, amount, close-date, forecast-category, engagement, and service changes. These are inputs to judgment, not universal scoring rules.
