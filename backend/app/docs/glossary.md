# E MboaGov MCP native AI Platform — Business Domain Glossary

## 1. Purpose

This document establishes the shared business vocabulary for the **MCP AI Native Platform**.

The project is entering a domain-modeling phase. Before diving deeper into technical design, database modeling, API contracts, scraping implementation, or backend services, we must first understand and define the **business domain** in which the platform operates.

The primary objective of this document is therefore to answer:

> **What are the business concepts represented by the MCP platform, and what does each concept mean?**

This glossary serves as the foundation for subsequent work, including:

* business rules;
* conceptual data modeling;
* entity relationships and cardinalities;
* database schema design;
* API design;
* backend services;
* data ingestion and scraping.

A shared understanding of the domain vocabulary is necessary to ensure that the system models real business concepts rather than assumptions made during technical implementation.



## 2. Scope

This document is intentionally focused on the **business vocabulary** of the platform.

It defines the meaning of the main concepts currently identified in the domain, including:

* taxpayer;
* tax regime;
* tax type;
* tax obligation;
* tax declaration;
* contribution;
* tax deadline;
* business activity;
* tax center;
* public tax data.

The document also identifies areas where a concept is **not yet sufficiently understood** and where further business research is required before technical decisions are made.


## 3. Non-Scope

This document does **not** define the technical implementation of the platform.

The following topics are intentionally outside the scope:

* PostgreSQL table definitions;
* primary keys and foreign keys;
* SQL schema design...

These decisions will be made **after the business domain has been sufficiently understood**.

The objective is to avoid the following sequence:

```text
Technology
    ↓
Tables
    ↓
Endpoints
    ↓
Trying to fit business concepts into the implementation
```

The preferred approach is:

```text
Business domain
    ↓
Shared vocabulary
    ↓
Business rules
    ↓
Conceptual model
    ↓
Technical architecture
    ↓
Implementation
```


## 4. Intended Audience

This document is intended for anyone involved in understanding, designing, or implementing the MCP AI Native Platform.

The primary audience includes:

* backend engineers;
* data engineers;
* system architects;
* product owners;
* domain researchers;
* contributors working on data acquisition or scraping.

Technical expertise is **not required to understand this document**. The glossary is written from a business-domain perspective.

A backend engineer should understand what the system is supposed to represent before deciding how to represent it in Python, FastAPI, Pydantic, or PostgreSQL.

Likewise, a database designer should understand the meaning of concepts and their relationships before deciding which tables, keys, and cardinalities to create.


## 5. Expected Outcome

After reading this document, the reader should be able to:

1. Understand the business domain addressed by the platform.
2. Use the same vocabulary when discussing the system.
3. Distinguish the major concepts in the domain.
4. Understand what each concept represents and what it does not represent.
5. Identify concepts that require further business research.
6. Participate in discussions about business rules.
7. Contribute to the future conceptual data model without relying on undefined assumptions.


# 6. Business Domain Overview

The E-MboaGov MCP AI Native Platform operates around the management and retrieval of information related to taxpayers and their fiscal environment.

At its current stage, the platform is expected to work with publicly available taxpayer data collected from DGI-related sources and, over time, support additional fiscal operations.

The domain can currently be viewed through the following questions:

```text
Who is the taxpayer?
        ↓
How is the taxpayer registered?
        ↓
Which tax regime applies to the taxpayer?
        ↓
Which business activity does the taxpayer perform?
        ↓
Which tax center is the taxpayer attached to?
        ↓
Which taxes and obligations may apply?
        ↓
What information must be declared?
        ↓
When must the obligation be fulfilled?
        ↓
How is the relevant amount calculated?
```

These questions should guide the future architecture of the system.


# 7. Glossary

## 7.1 Taxpayer

**Term:** `TAXPAYER`

### Definition

A taxpayer is an entity registered with the tax administration and subject to one or more fiscal requirements.

For the current dataset, a taxpayer is primarily represented by an organization or company identified through information such as:

* NIU;
* CRI;
* company name;
* tax regime;
* principal activity;
* tax center of attachment.

### Current understanding

The `NIU` is currently considered the primary **business identifier** used to identify a taxpayer in the system.

However, the technical identity of the entity should remain a separate concern from its business identification.

### Key question

> Does the platform currently support only legal entities, or should the concept of taxpayer eventually include natural persons?

This question should be answered before finalizing the conceptual model.



## 7.2 Tax Regime

**Term:** `TAX_REGIME`

### Definition

A tax regime represents the fiscal framework under which a taxpayer operates.

The regime may influence:

* applicable tax obligations;
* declaration requirements;
* calculation rules;
* reporting requirements.

### Business meaning

A taxpayer is subject to a tax regime.

```text
TAXPAYER
    │
    │ is subject to
    ▼
TAX_REGIME
```

### Open questions

* Can a taxpayer have more than one tax regime at the same time?
* Can the tax regime change over time?
* Are tax obligations determined exclusively by the tax regime?
* Are there additional conditions that determine whether an obligation applies?



## 7.3 Business Activity

**Term:** `ACTIVITY`

### Definition

A business activity represents the principal economic activity performed by a taxpayer.

Examples may include:

* commerce;
* services;
* technology;
* agriculture;
* transportation.

The exact list and classification must be derived from the available DGI data.

### Business meaning

```text
TAXPAYER
    │
    │ performs
    ▼
ACTIVITY
```

### Open question

The current dataset contains a principal activity. It must still be determined whether a taxpayer can have multiple activities or whether only one principal activity is relevant to the system.


## 7.4 Tax Center

**Term:** `TAX_CENTER`

### Definition

A tax center represents the administrative tax unit or center to which a taxpayer is attached.

The current dataset contains information referred to as:

* CRI;
* centre de rattachement.

Further business research is required to determine whether these represent:

* the same concept;
* a code and a descriptive name;
* or two different administrative concepts.

### Business meaning

```text
TAXPAYER
    │
    │ is attached to
    ▼
TAX_CENTER
```

### Open question

> What is the exact meaning of CRI in the available DGI data?

This must be clarified before the attributes of the concept are finalized.


## 7.5 Tax Type

**Term:** `TAX_TYPE`

### Definition

A tax type represents a category of tax or fiscal levy.

Examples may include:

* Value Added Tax;
* corporate income tax;
* other tax categories.

The purpose of this concept is to distinguish **what is being taxed** from **what the taxpayer is required to do**.

### Important distinction

A tax type is not automatically an obligation.

For example:

```text
Tax Type:
Value Added Tax
```

is different from:

```text
Tax Obligation:
Submit the VAT declaration
```

The first identifies the fiscal category.

The second identifies an action or responsibility.

### Open question

The actual tax categories supported by the platform must be based on verified fiscal information.


## 7.6 Tax Obligation

**Term:** `TAX_OBLIGATION`

### Definition

A tax obligation represents a fiscal responsibility that must be fulfilled by a taxpayer under applicable rules.

Examples may include:

* declaring a tax;
* submitting required fiscal information;
* paying a tax;
* reporting information within a defined period.

### Business meaning

A taxpayer may be subject to tax obligations.

```text
TAXPAYER
    │
    │ is subject to
    ▼
TAX_OBLIGATION
```

### Relationship with Tax Regime

A tax regime may influence which obligations apply to a taxpayer.

However, the exact business rules must be established before defining the final relationship between:

```text
TAX_REGIME
    │
    ▼
TAX_OBLIGATION
```

The relationship should not be finalized based solely on assumptions.


## 7.7 Tax Deadline

**Term:** `TAX_DEADLINE`

### Definition

A tax deadline represents the latest date or time by which a tax obligation must be fulfilled.

### Example

```text
Obligation:
Submit a declaration

Deadline:
A specific date or date determined by a rule
```

### Important distinction

A deadline may be:

1. a fixed date; or
2. a deadline calculated from a rule.

For example:

```text
15 September 2026
```

is a specific deadline.

Whereas:

```text
15th day of the month following the reporting period
```

is a deadline rule.

This distinction must be clarified before deciding whether a deadline should be represented as:

* an independent business concept; or
* an attribute or rule of a tax obligation.



## 7.8 Tax Declaration

**Term:** `DECLARATION`

### Definition

A tax declaration represents information submitted by a taxpayer to satisfy a tax-related reporting obligation.

A declaration generally has a relationship with:

* a taxpayer;
* an obligation;
* a reporting period;
* submitted information.

### Business meaning

```text
TAXPAYER
    │
    │ submits
    ▼
DECLARATION
    │
    │ fulfills
    ▼
TAX_OBLIGATION
```

### Open questions

* Can one declaration satisfy multiple obligations?
* Can an obligation require multiple declarations over different periods?
* What does "submit declaration" mean within the platform?
* Does the platform submit information to an external DGI system, or does it only prepare and validate declarations?

This last question is particularly important because it changes the meaning of the `Submit Declaration` capability.



## 7.9 Contribution

**Term:** `CONTRIBUTION`

### Current Definition

A contribution is currently understood as a monetary amount resulting from a fiscal calculation.

However, this definition is **provisional**.

### Why the concept is currently unclear

The term "contribution" may refer to different things:

* a calculated tax amount;
* an amount due;
* an amount declared;
* an amount to be paid;
* a payment already made.

These are not necessarily the same business concepts.

For example:

```text
Calculated amount
      ↓
Amount declared
      ↓
Amount due
      ↓
Payment
```

Each step could potentially represent a different concept.

### Important rule

The `CONTRIBUTION` concept must be clarified before finalizing its relationships with:

* `DECLARATION`;
* `TAX_TYPE`;
* `TAX_REGIME`;
* `TAXPAYER`.

### Open question

> What exactly does "Calculate Contribution" mean as a business capability?

This is one of the highest-priority questions for future domain research.



## 7.10 Data Source

**Term:** `DATA_SOURCE`

### Definition

A data source represents the origin from which information is collected.

For the current platform, an important data source is information made publicly available through DGI-related systems.

### Business meaning

The platform uses external sources to obtain information.

This concept is included in the glossary because understanding the origin of data is part of understanding the system's business context.

Technical details about how data is collected are outside the scope of this document.



## 7.11 Public Taxpayer Dataset

**Term:** `PUBLIC_TAXPAYER_DATASET`

### Definition

A public taxpayer dataset represents a collection of taxpayer information that can be retrieved from an available public source and made accessible through the platform.

The currently known information includes:

* company name;
* CRI;
* NIU;
* principal activity;
* tax regime;
* tax center of attachment.

### Current limitation

The current datasets do not provide enough information to determine whether a taxpayer is:

* active;
* inactive.

The platform should therefore avoid presenting this information as known until a reliable source has been identified.


## 7.12 Taxpayer Status

**Term:** `TAXPAYER_STATUS`

### Definition

Taxpayer status represents the known registration or operational status of a taxpayer.

Possible values may eventually include:

* active;
* inactive;
* unknown.

### Current limitation

The available scraped datasets do not currently provide a reliable status value.

Therefore, the system must distinguish between:

```text
The taxpayer is inactive
```

and:

```text
The system does not know whether the taxpayer is active or inactive
```

The second case represents an **unknown state**, not an inactive taxpayer.



# 8. Concepts That Require Further Research

The following concepts should not yet be treated as fully defined:

| Concept                     | Reason                                                                       |
| --------------------------- | ---------------------------------------------------------------------------- |
| Contribution                | The business meaning is ambiguous                                            |
| Tax Deadline                | It is unclear whether it is a date, rule, or separate entity                 |
| Tax Obligation              | The exact applicable obligations are not yet known                           |
| Tax Regime ↔ Tax Obligation | The business relationship and cardinality require verification               |
| Taxpayer Status             | A reliable data source is not yet identified                                 |
| Declaration Submission      | The actual scope of submission must be clarified                             |
| Taxpayer                    | The scope of taxpayers must be confirmed: company only or all taxpayer types |

These uncertainties are not problems in the model. They are **research questions** that must be answered before technical decisions are finalized.



# 9. Next Steps

Once the glossary has been reviewed and the ambiguous concepts have been clarified, the next phase will be to define the **business rules**.

Examples of questions to answer include:

* What determines a taxpayer's tax regime?
* Can a taxpayer change regime?
* Which obligations are applicable to which regimes?
* Can the same obligation apply to multiple regimes?
* Does every obligation have a deadline?
* How are deadlines determined?
* What exactly is calculated by the `Calculate Contribution` capability?
* What is the relationship between a calculation and a declaration?
* What does the platform mean by submitting a declaration?



## Conclusion

The purpose of this glossary is not to design the database.

Its purpose is to ensure that the platform is designed around a shared and accurate understanding of the fiscal domain.

The MCP AI Native Platform should first understand:

> **What the business concepts are, what they mean, and how they relate to each other.**

Only then should the project decide:

> **How to represent them technically.**