# d-sql | SQL: 표에 정확하게 물어보기 | 지점별로 대출이 두 건 이상인 곳만 뽑아 보세요. 답은 짧지만 WHERE와 HAVING을 헷갈리면 틀려요.
@@use
- 표를 주고 SQL문을 직접 쓰라고 할 때
- 삭제나 수정이 왜 오류가 나는지 설명하라고 할 때
@@easy
SQL은 **무엇을 원하는지** 적는 말이에요. 어떻게 찾을지는 데이터베이스가 알아서 정해요.
@@terms
테이블 = 줄과 칸으로 된 표
조인(JOIN) = 두 표를 같은 값끼리 옆으로 붙이기
집계 = 여러 줄을 세거나 더해 하나로 만들기
NULL = 값이 비어 있다는 표시
@@body
### 쓰는 순서와 실행되는 순서가 달라요
`SELECT`를 맨 먼저 쓰지만, 데이터베이스는 `FROM`부터 읽어요. 이 순서를 알면 헷갈리는 문제가 거의 풀려요.

![SQL이 실행되는 순서와 단계마다 줄어드는 줄 수](exam/img/d-sql-1.png)

**그림 읽는 순서**
1. ① 표를 가져와 붙이고(FROM, JOIN), `WHERE`로 **줄**을 걸러요.
2. ② `GROUP BY`로 묶은 다음 `HAVING`으로 **묶음**을 걸러요.
3. ③ 이제야 `SELECT`로 열을 고르고 `ORDER BY`로 세워요.

그래서 `WHERE`에는 `COUNT(*)`를 못 써요. 그때는 아직 묶기 전이거든요.

### 키부터 정리해요
- **기본키**(PK): 한 줄을 딱 하나로 가리키는 열이에요. 비어 있을 수 없고 겹칠 수 없어요.
- **외래키**(FK): 다른 표의 기본키를 가리키는 열이에요. 없는 값을 가리키면 안 돼요. 이걸 **참조 무결성**이라고 해요.
- **후보키**: 기본키가 될 수 있는 최소한의 열 묶음이에요. **슈퍼키**는 구분은 되지만 최소가 아니어도 돼요.

### 표를 만들고 넣어요
아래 결과는 SQLite로 실제로 돌린 거예요. 제품마다 오류 문구는 조금 달라요.

```sql run
CREATE TABLE 지점 (지점ID CHAR(3) PRIMARY KEY, 지점명 VARCHAR(20) NOT NULL);
CREATE TABLE 대출 (대출번호 INT PRIMARY KEY, 상품 VARCHAR(20), 금액 INT, 지점ID CHAR(3),
                   FOREIGN KEY (지점ID) REFERENCES 지점(지점ID));
INSERT INTO 지점 VALUES ('B01','시청'), ('B02','해운대'), ('B03','둔산');
INSERT INTO 대출 VALUES (1,'전세',120,'B01'), (2,'신용',30,'B01'), (3,'전세',90,'B02'),
                       (4,'신용',20,'B02'), (5,'사업자',200,'B01');
SELECT * FROM 대출 ORDER BY 대출번호;
```
```walk
지점 표를 만들어요. 지점ID가 기본키예요.
대출 표의 지점ID는 지점 표를 가리키는 외래키예요.
지점 셋과 대출 다섯 건을 넣어요. 교육용 가상 자료이고 금액 단위는 백만 원이에요.
잘 들어갔는지 모두 꺼내 봐요.
?? REFERENCES 지점(지점ID) = 지점 표의 지점ID를 가리킨다는 뜻이에요 ;; NOT NULL = 비워 둘 수 없어요
```

### 지점별로 묶고, 묶음을 걸러요
신용이 아닌 대출이 두 건 이상인 지점을 찾아요. 이 문장 하나에 다 들어 있어요.

```sql run
SELECT b.지점명, COUNT(*) AS 건수, SUM(l.금액) AS 합계
FROM 대출 l JOIN 지점 b ON l.지점ID = b.지점ID
WHERE l.상품 <> '신용'
GROUP BY b.지점ID, b.지점명
HAVING COUNT(*) >= 2
ORDER BY 합계 DESC;
```
```walk
대출과 지점을 지점ID가 같은 줄끼리 붙여요.
신용 대출은 묶기 전에 WHERE로 빼요.
지점마다 묶어 건수와 합계를 내요.
건수가 두 건 이상인 묶음만 HAVING으로 남겨요.
합계가 큰 순서로 세워요.
?? <> = 같지 않다는 뜻이에요 ;; AS 건수 = 결과 열에 붙이는 이름이에요 ;; DESC = 큰 것부터예요. 안 쓰면 작은 것부터(ASC)예요
```

대출이 없는 지점까지 0건으로 보이려면 지점 쪽에서 **LEFT JOIN**을 해요. 이때는 `COUNT(*)`가 아니라 `COUNT(l.대출번호)`를 세요. `COUNT(*)`는 빈 줄도 1로 세거든요.

![JOIN과 LEFT JOIN에서 대출이 없는 지점이 남는지 비교](exam/img/d-sql-2.png)

**그림 읽는 순서**
1. ① **JOIN**은 짝이 있는 지점만 남겨요. 대출이 없는 둔산은 사라져요.
2. ② **LEFT JOIN**은 왼쪽 표를 모두 남겨요. 둔산도 0건으로 보여요.

```sql run
SELECT b.지점명, COUNT(*) AS 틀린건수, COUNT(l.대출번호) AS 맞는건수
FROM 지점 b LEFT JOIN 대출 l ON l.지점ID = b.지점ID
GROUP BY b.지점ID, b.지점명 ORDER BY b.지점ID;
```

<mark>WHERE는 묶기 전에 줄을, HAVING은 묶은 뒤에 묶음을 걸러요.</mark>

### 지우려는데 오류가 나요
대출이 가리키고 있는 지점을 지우면 어떻게 될까요?

```sql run
DELETE FROM 지점 WHERE 지점ID = 'B01';
DELETE FROM 지점 WHERE 지점ID = 'B03';
SELECT * FROM 지점;
```
```walk
B01은 대출 세 건이 가리키고 있어서 거절돼요. 참조 무결성을 지키는 거예요.
B03은 가리키는 대출이 없어서 지워져요.
남은 지점은 두 곳이에요.
```

푸는 방법은 세 가지예요. 대출 줄을 먼저 옮기거나 지워요. 표를 만들 때 `ON DELETE CASCADE`(같이 지우기)나 `ON DELETE SET NULL`(비우기)을 정해 둬요. 금융 자료에서는 기록이 통째로 사라질 수 있어서 CASCADE를 조심해요.

### 명령어는 네 갈래예요
| 갈래 | 하는 일 | 명령어 |
|---|---|---|
| DDL | 틀을 만들고 고쳐요 | CREATE, ALTER, DROP, TRUNCATE |
| DML | 자료를 다뤄요 | SELECT, INSERT, UPDATE, DELETE |
| DCL | 권한을 다뤄요 | GRANT, REVOKE |
| TCL | 작업을 확정하거나 되돌려요 | COMMIT, ROLLBACK, SAVEPOINT |

```sql
ALTER TABLE 지점 ADD COLUMN 전화 CHAR(12);
UPDATE 지점 SET 지점명 = '센텀' WHERE 지점ID = 'B02';
GRANT SELECT, UPDATE ON 대출 TO teller WITH GRANT OPTION;
REVOKE UPDATE ON 대출 FROM teller;
```

`WITH GRANT OPTION`은 받은 권한을 다른 사람에게 또 줄 수 있게 해요. 데이터베이스 제품마다 문법이 조금씩 달라요.

### 더 깊이: 뷰는 이름 붙인 질문이에요
```sql run
CREATE VIEW 전세대출 AS SELECT 대출번호, 금액, 지점ID FROM 대출 WHERE 상품 = '전세';
SELECT * FROM 전세대출;
```

**뷰**는 자료를 따로 저장하지 않고, 부를 때마다 원래 표에서 꺼내요. 복잡한 질문을 숨기고, 보여 줄 열만 골라 보안에도 도움이 돼요. 대신 묶거나 여러 표를 붙인 뷰는 수정이 안 될 때가 많아요.

### 더 깊이: 트리거와 인덱스
**트리거**는 INSERT, UPDATE, DELETE가 일어나면 저절로 실행되는 코드예요. 기록을 남길 때 편해요. 조심할 점은 이래요.
- 눈에 안 보이게 실행돼서 문제를 찾기 어려워요.
- 트리거가 다른 트리거를 불러 끝없이 이어질 수 있어요.
- 한 줄마다 실행되면 많이 넣을 때 느려져요. 트리거에서 오류가 나면 원래 작업도 취소돼요.

**인덱스**는 책 뒤의 찾아보기예요. 조회는 빨라지지만, 넣고 고칠 때마다 인덱스도 고쳐야 해서 느려지고 저장 공간도 더 써요. 값이 다양한 열, 자주 찾는 열에 만들어요.
@@miss
- **WHERE에 집계 함수 쓰기.** `WHERE COUNT(*) >= 2`는 오류예요. HAVING을 써요.
- **NULL을 `= NULL`로 찾기.** `IS NULL`이라고 써야 해요. NULL과 비교하면 참도 거짓도 아니에요.
- **SELECT에 있는데 GROUP BY에 없는 열.** 집계 함수로 감싸거나 GROUP BY에 넣어요.
@@quiz
Q: `COUNT(*)`와 `COUNT(열)`은 무엇이 다를까요?
A: `COUNT(*)`는 줄 수를 모두 세고, `COUNT(열)`은 그 열이 NULL이 아닌 줄만 세요.
Q: 이름이 '김'으로 시작하는 직원을 찾는 조건은 어떻게 쓸까요?
A: `WHERE 이름 LIKE '김%'`예요. `%`는 아무 글자나 0개 이상, `_`는 딱 한 글자예요.
Q: DELETE, TRUNCATE, DROP은 무엇이 다를까요?
A: DELETE는 조건에 맞는 줄을 지우는 DML이에요. TRUNCATE는 표의 틀은 두고 모든 줄을 빠르게 비워요. DROP은 표 자체를 없애요.
@@write
Q: 직원(직원ID, 이름, 부서ID), 부서(부서ID, 부서명)가 있어요. 직원이 3명 이상인 부서의 부서명과 직원 수를 직원 수가 많은 순서로 조회하는 SQL문을 쓰고, HAVING을 쓴 이유를 설명하세요.
A: SQL문은 다음과 같다.

```sql
SELECT d.부서명, COUNT(*) AS 직원수
FROM 직원 e JOIN 부서 d ON e.부서ID = d.부서ID
GROUP BY d.부서ID, d.부서명
HAVING COUNT(*) >= 3
ORDER BY 직원수 DESC;
```

직원 수는 부서별로 묶은 뒤에야 정해지는 값이다. WHERE는 그룹으로 묶기 전에 행을 거르므로 집계 함수를 쓸 수 없고, 그룹을 거르는 HAVING을 써야 한다.
C: 두 표를 부서ID로 조인했다
C: GROUP BY와 HAVING COUNT(*) >= 3을 썼다
C: WHERE는 묶기 전, HAVING은 묶은 뒤라고 설명했다
Q: 외래키가 참조하는 부모 행을 삭제할 때 오류가 나는 이유와 해결 방법을 두 가지 쓰세요.
A: 자식 테이블의 외래키가 그 행을 참조하고 있으면, 삭제했을 때 존재하지 않는 값을 가리키게 되어 참조 무결성 제약조건에 어긋난다. 그래서 데이터베이스가 삭제를 거부한다. 첫째, 자식 행을 먼저 삭제하거나 다른 부모를 참조하도록 수정한 뒤 부모 행을 삭제한다. 둘째, 외래키를 정의할 때 ON DELETE CASCADE나 ON DELETE SET NULL을 지정해 자식 행을 함께 삭제하거나 NULL로 바꾸게 한다.
C: 참조 무결성을 위반한다고 썼다
C: 자식 행을 먼저 처리하는 방법을 썼다
C: ON DELETE 옵션을 썼다
