## Procucts

- id
- cakto_product_id
- name

## Orders

Tabela
- id: UUID PK
- provider VARCHAR(20)
- order_id VARCHAR(128)
- product 

- user_id BIGINTEGER
- amount
- status

- created_at TIMESTAMP NOT NULL,
- updated_at TIMESTAMP NOT NULL,

- UNIQUE (provider, provider_order_id)
