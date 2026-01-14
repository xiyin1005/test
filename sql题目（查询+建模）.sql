--查询
SELECT COUNT(*) as user_count
FROM (
    SELECT 
        user_id,
        COUNT(*) as level_count  
    FROM event_log
    WHERE event_timestamp >= UNIX_TIMESTAMP('2020-09-01 00:00:00') 
      AND event_timestamp < UNIX_TIMESTAMP('2020-10-01 00:00:00')  
    GROUP BY user_id
    HAVING level_count >= 1000 AND level_count < 2000   
) as user_stats;

--建模
-- 1. 创建俱乐部表
CREATE TABLE Clubs (
    club_id VARCHAR(50) PRIMARY KEY,        -- 俱乐部唯一ID
    name VARCHAR(100) NOT NULL,             -- 俱乐部名称
    address VARCHAR(200),                   -- 俱乐部地址
    contact_details VARCHAR(200),           -- 联系信息
    founded_date DATE                       -- 成立日期
);

-- 2. 创建排名表
CREATE TABLE Ranks (
    rank_id VARCHAR(20) PRIMARY KEY,        -- 排名ID
    rank_name VARCHAR(50) NOT NULL,         -- 排名名称
    description VARCHAR(200)                -- 排名描述
);

-- 3. 创建棋手表
CREATE TABLE Players (
    player_id VARCHAR(50) PRIMARY KEY,      -- 棋手唯一ID
    name VARCHAR(100) NOT NULL,             -- 棋手姓名
    address VARCHAR(200),                   -- 地址
    contact_details VARCHAR(200),           -- 联系信息
    birth_date DATE,                        -- 出生日期
    nationality VARCHAR(50),                -- 国籍
    current_rank_id VARCHAR(20),            -- 当前排名ID
    
    FOREIGN KEY (current_rank_id) REFERENCES Ranks(rank_id)
);

-- 4. 创建会员表（俱乐部与棋手的多对多关系）
CREATE TABLE Members (
    membership_id VARCHAR(50) PRIMARY KEY,  -- 会员关系ID
    player_id VARCHAR(50) NOT NULL,         -- 棋手ID
    club_id VARCHAR(50) NOT NULL,           -- 俱乐部ID
    join_date DATE NOT NULL,                -- 加入日期
    leave_date DATE,                        -- 离开日期（为空表示当前会员）
    
    FOREIGN KEY (player_id) REFERENCES Players(player_id),
    FOREIGN KEY (club_id) REFERENCES Clubs(club_id)
);

-- 5. 创建锦标赛表
CREATE TABLE Tournaments (
    tournament_code VARCHAR(50) PRIMARY KEY, -- 锦标赛唯一代码
    name VARCHAR(100) NOT NULL,             -- 锦标赛名称
    start_date DATE NOT NULL,               -- 开始日期
    end_date DATE NOT NULL,                 -- 结束日期
    organizer_club_id VARCHAR(50),          -- 主办俱乐部ID
    organizer_other VARCHAR(100),           -- 其他主办方
    
    FOREIGN KEY (organizer_club_id) REFERENCES Clubs(club_id)
);

-- 6. 创建锦标赛赞助方表
CREATE TABLE Tournament_Sponsors (
    id VARCHAR(50) PRIMARY KEY,             -- 赞助关系ID
    tournament_code VARCHAR(50) NOT NULL,   -- 锦标赛代码
    sponsor_name VARCHAR(100) NOT NULL,     -- 赞助方名称
    
    FOREIGN KEY (tournament_code) REFERENCES Tournaments(tournament_code)
);

-- 7. 创建锦标赛参赛记录表
CREATE TABLE Tournament_Registrations (
    registration_id VARCHAR(50) PRIMARY KEY, -- 参赛记录ID
    player_id VARCHAR(50) NOT NULL,         -- 棋手ID
    tournament_code VARCHAR(50) NOT NULL,   -- 锦标赛代码
    
    FOREIGN KEY (player_id) REFERENCES Players(player_id),
    FOREIGN KEY (tournament_code) REFERENCES Tournaments(tournament_code)
);

-- 8. 创建比赛表
CREATE TABLE Matches (
    match_id VARCHAR(50) PRIMARY KEY,       -- 比赛ID
    tournament_code VARCHAR(50) NOT NULL,   -- 锦标赛代码
    round_number INT NOT NULL,              -- 轮次
    white_player_id VARCHAR(50) NOT NULL,   -- 白方棋手ID
    black_player_id VARCHAR(50) NOT NULL,   -- 黑方棋手ID
    match_date DATE NOT NULL,               -- 比赛日期
    result VARCHAR(20),                     -- 比赛结果
    venue VARCHAR(100),                     -- 比赛地点
    
    FOREIGN KEY (tournament_code) REFERENCES Tournaments(tournament_code),
    FOREIGN KEY (white_player_id) REFERENCES Players(player_id),
    FOREIGN KEY (black_player_id) REFERENCES Players(player_id)
);