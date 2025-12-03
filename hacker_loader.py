from typing import Set

def get_hacker_addresses() -> Set[str]:
    """
    Returns the set of wallet addresses (IoC) identified in the Upbit security notice (2025-11-27).

    Parses raw text data to provide a normalized set of unique wallet addresses 
    for use in transaction tracking and blocking.

    Returns:
        Set[str]: A set of unique attacker wallet addresses (deduplicated).
    """
    
    # List of wallet addresses identified as related to the security breach (Source: Upbit Official Notice)
    # Format: [Token Symbol] [Wallet Address]
    # Link: https://upbit.com/service_center/notice?id=5800&view=share
    raw_ioc_data = """
    2Z 4QQMzHnfbMNNhiXoeKF8oDTuoH5UwnbqYXx758kdVCUQ
    2Z CNkJKQzxPocsTLBdwpF87ASTAD7N1Cg4v8E39mxJucba
    2Z EqTn5VVtr7xgCgEF5mwBETFoad4pRhBH84W4K5CAWPCX
    2Z EYfSmgMAepxG7TBYac1HZ3VFkGqYwo3LFUVUMnYFHAut
    2Z FQj3FoGzdBi24MdCE22PsTTyqNWgxmWeqhEWeg6ca3Lp
    ACS 8indGV1Bv9p5eWRs4761HUqpsUTFqTXMjkmRbvvtEN3C
    ACS H62sdpAruFwnCFFy1CdmztSeBgZJ8JKrJEkm183Cpbvz
    BONK 273CryayMgF15H5yx3LsDxVgEt5HkbweT4qTraaw1Vnm
    BONK 29g7f1ZKDqhZ5Y9Ztnwqdt7Ga9uUViDRVyVWHfAMbf6e
    BONK 5AwrmyGoB37eGtvDyV7R1FXKVLVbWNjZfsLxNt5ta2Bp
    BONK 6duCWkZtehqSuZv3PFDYYM1cDWrCGDQqfYp6GLVL3ra1
    BONK DiaqxzJyTuhAowJL2aaQHkJCwMgzzL56wq3hQ8a3cm7h
    BONK Hfjh1JKXGs7pvpQLbowo37qFBmfNQcnV3TGSn2zZ77ms
    BONK wiiERajmqsxg7kfrPTx9QbR1JLTqBXpEnZmTnfvjJLp
    DOOD 778TsNF5a6hwYB4EEgY1AqF3c2C4sf8sAW69zSFA26Hm
    DOOD FKCSDn9aVc9GnZzRiL6NCujnfLCfZvJSAzoUDmZSVKAH
    DOOD HoQbLXUoYBU9cHghqm9iG3kJaCENJ6zrSwiPQm8qmcTH
    DRIFT 3GJzqZMG88UP58zKPmS4tT1mCagY66cteQoLWjCUPFTM
    DRIFT 6vfJXorLmhHPUXizFRAM585YQjxhkd9h6YUiJgU8Vjvs
    DRIFT 7SmevKfdrN6ZyueatkpkK5BHuC351oENNyEWmTTVGH3g
    DRIFT 7tzjjkgkvgDPwZMZrMNU5fh2QxqFGbL4LZ7ZeQ5gm2Ru
    DRIFT Ba27bfPZ6BBhSmB7SHqL4X3zQtcveJpkRqoU2R4yiUTL
    DRIFT CH83uBhAPxCfzPSZVCdC4ogVSPTWwhDNeRTitPEdQniP
    DRIFT CnkUNcugwd4ZjmdgBidpWG2Qcnn2eRy1wNwpFVfGHn9d
    HUMA 8kio4pi8qJLSfApato6HKUTnwAgSQJXVz6epQMbuGFDu
    IO 4QboWcfx9JqgqpZZ5h22ZRiQqWK85VgzMrscm9Ba2TWE
    JTO 5uHWsiQMoaa9ABmZu7SR5A5iNvVxsD4ij8QPR4ETGxd3
    JTO 8fc3CF6vg33Fv7Japqq2cPdAQjKMSVe7tK3RYVRGcFGX
    JTO 8tdc5MjA7ZSUkcZQAreYbjWwm85Eca7vcVaPjDx9Mxgp
    JTO 9AbTm3R4UTmjpYSm2TGTtzvWGHeoDCVD5eaJb3sHbWem
    JTO AVak9xtwMByVGbkXn2ANyx28SXxwpME6pdtHDFUfG9q6
    JTO DcrLPZWnsjdRpJJ4kwv6vyjV4k6NEaxpLa2ee7GYa6gL
    JUP 23JPm15PgYWV5uTnjADEVN8uSma2rdcULq3EGciTArzS
    JUP AHqD9krzHQ1hCUAHZYbtnhGSCzQxiCUDmtgAFXUVwNLj
    JUP CUemdkHiEw57LVkfgEVpT55XBXYp8BcUFaur13mpGke
    JUP DxAMMBpyxDiNXrzfyJGGQTBC6U3mAHZB76jzGWq8BSTK
    JUP J8ei71fR8Z3nPccUJLBu7L6MshAY9aJHr2drG4hhVDbF
    LAYER 34isZocVWsrhivLHfg3g9ChvXu3X6Qk4b64LioRGQtdC
    LAYER 5ZxPnk6CucskqzjKBgz94DNVHRsouXdKn7Pwk35mBq8j
    LAYER 6MmPobJumCoFnYF37J8uE2knmMZEuBnKELUkwXCzQnHu
    LAYER 6qQNyCKAT9oY3JXpPMMTkgrzVzku998t5wxXpRv2s18v
    LAYER 8JqE4izfxY86xJhDRWUaFUH9wd29MQrCXzvCuaqRiDBz
    LAYER 9ecsM84ETJDKfnEKsutcGRMsEg3d4dpJRB96QFoYgzUM
    LAYER DjyRtZuWoacxV9JnPwCyMSeCKfnqhVUbBZapgFUpTma3
    LAYER EGnXZM8Da2RbXg2EsTxgADDTCBRQJSzNAdVM175aU7qi
    LAYER EH88gQbvuepEAqYKjBkqCZhwLwXibGPixW7Zx7oFMTZf
    LAYER Ek24C5aPLQmJfHXsxv3gw3m9y5W8V4iRXfKZo7USssPQ
    ME 49aeLha1g7yCVms1EmUmSP1AFFjkz6W83oPoGENiWLgu
    ME 77gSQcsMkumJVuyADCw4eW4XU7JULBVp6f7kvjrFeAAY
    ME 8woDfek77yQqLZ6Ma2aQTDYRsToXjXR84mEaF5GgAaEe
    ME BnMQhFV7NiAsrFfbgUDB5WK5rS3qTSJTn7EZmrP9Zmo6
    ME EsdNE9jGp6TaYKXiBFPuX6FeP3m2MjrT2mi23Q1TWDu8
    MEW 28DovL6SCsR1jiZ7XqRvsAoRtMTj2uG4GwWYj3fUH7cx
    MEW 8FZuFMANJKL8berVy4TBvfG5XoFYzZ8CBEh1xJVpx5om
    MEW FQefWhGxD23sCGBtS4nq48cupYRG3ELrj1fBqSjxesXM
    MOODENG 4TzbRqrKwutciPaNEa6YqcNSfoG4g1QiNYWKtGm1dNSa
    MOODENG 7wS5JRvrxnBarn7M3gdjXbDmEyu4Rhj1aMB25AtvuTqz
    MOODENG 8HQ5Z83TwihgSwgaCTJ8ukVoxMkMaxAMoKS8xjZYXEyT
    ORCA 4vHZrupbH9Hfp964fwosSDxcA3KgWDDHRq6QkqUojWZP
    ORCA GXibiswSG4o1FqysuMF5x2cJVcMYF1BYxKBTpTq5dSKV
    ORCA HNxhUkis87dBPu4Gvgg9rAbj9warxpvtTUkYHnsH2NGX
    PENGU 2H6KW6shWXareT25qiyysrCHyAckrkvjBGAq9irj2vCh
    PENGU 55ikVVSvxL7tD9en4dQyndAjKeAhq485uKRN6bJ5Uyuh
    PENGU 5Woi5PUhAQ3FomkEXeQ6ir2G2jqNmdB29DVsoi4x7un1
    PENGU 7mv5jhXG71xoe9apNa45wJmZS29BcsTzsrEektp2jBmA
    PENGU F98CMqXYq8vidhBHdh7Z28YjKRaqpQTPpodkKyWEVLhU
    PENGU FbvekQxrd2mucLAmmQXQJJPKNwydbaz6gcx4KRPy4PnA
    PYTH 6nSqt9Q6m3DHh3aFZEXMk8bpbN9D1TLfKPpjweaLRH8i
    PYTH 6xcBbyG4Udevcmg4un3rffuhWHhBbYMcQjJNvrDJZCDE
    PYTH 7ZkUtct36tB9myLiBHSB8KKq4kT1hUt4pgMqFk2338oD
    PYTH CGuZSc56uS5JAsF6TKezupXvvKDACkPsvYWjuynPXeMM
    PYTH Dvm8QyTnHhAgEVTxvoipY53ahmgkxAQ7LGfAiqBPtSP8
    PYTH F6mfc6oXnRcUEoQJzx1WHPNMHC7a3ARNdxdwhtS2Ateo
    PYTH FrhEDdNNT5RTv3hrFGuv4bcfxLrRPzfM5MQFEmfC5HJd
    PYTH GutanxjQ2NZbXmdgj3cK1TkwUcdKVqKb22XAVBjsdu8i
    PYTH HmHcjDeXhx7PaAxy5zikSFGdgVLY6vkiXFDPeJoH9Vke
    PYTH Hr9wBMxZaCXXSkGoPvoy1Z18xMcgjnuKqXGi6vuoNcvA
    RAY 4hSNac6jjENHD7AbDsM95kdKVMzrrPs9tVuSm9svLrne
    RAY GoCVZSE3xyH7nocTWvLtvcJpBznD72HY6aiRJg4hvsL6
    RENDER 3iRkfuZy3APvsw23gLMavMtYNSLcviQjLVvKk8GS1AVN
    RENDER 7Hxs4GDhhR4CCAh62EY6Zm1kaUBU6zHxfK93Y1EaJWRM
    RENDER 8myrEjHCa8QrMysHSxnMx9Czyf26ZzjyYj84NbWbjX38
    RENDER 9291LjoQKXG2bgohYGnhckkxUDpWop8RKjE5kUfJNHcN
    RENDER A21StenBMbSWx5kaVJyxKRFdwRnWgLNdvQdBj8MEiatr
    RENDER AMjSZo2LE2mLuPnXEAXGFXpcXb9wtPGXPACEnA9cxBWp
    RENDER Bug9KZwRajBNaopJJbAcifEzTKCZJZD2BxNq5Y8swnP7
    RENDER C4cs5xbe4jZupSYJtqEUkTzGvnx9G8ees7S8LjBd6erb
    RENDER CEUwNf5oicufzP4MWwph5W7Q2Y6KmXiktxaAVLbLj9Cs
    RENDER ChrdTjSExffySqKKAysF9NKT6J4PJURBhog8JjDhMs2i
    RENDER EdLRWKivRGxEVC5SikTTCosuuqoVyvLq4oUCP3nSEXve
    RENDER LYe61EKG9mzeXAFVmVTEQvuLCAcyonXZLjKPvTHFVyb
    SOL 2bhVZDJjRLTdJJZWtCC25t3bDY3iXQP7LXY2oQtRJJTA
    SOL 2HABaEkbU9TUbFjz9WJPSXqXq3MaQY3wfPHVSiTpTwnR
    SOL 2JFdo2PwPTxzBHcxrtiqX3hHe3aUgnNaVL3Fa3Cc1pYh
    SOL 31DrVuUpacWvPRtB8gAbYM1H7rXCN8wBjeFkeFZdbXCk
    SOL 33jzE31DDMF1cPdoLw8o8v5fiiiSTTyTSKrKRUJyRWWg
    SOL 3Bk3JmJ5z2xBEKJkBX1TXauvzqwm4Ba48y2JZi54RKxz
    SOL 3fjKdyryhizPUtBpAHxHs9tFxbTBdczYJcpFAwJC5hyH
    SOL 3p9kTcLwgwGeWg2FuPSnf2btviTsGB8pBMvrqCLqRLHq
    SOL 3x5bv7c4dc1cq3AjFWrg4JanVj3rT8wDyritTSTbkUc2
    SOL 4F33E2LwFrEMam2zkit8bG7gLhQ2ZLS2VR6bgTeXtA7S
    SOL 4zyeZcvzVXEWGqJfgpe3NWGbg9J3g6zZDEDfiRPpL6rs
    SOL 5dorac4RBEp1ht2yNsfq6tEgmRqYoFsmnyrty8mqLYWc
    SOL 5ZbtMDjydHuQfKv6sCR3j1rhnpR5PvKnJffout7MhqHL
    SOL 6CkMXbwdENFKvdNkq3QFuRc9m5f9DPu7GEgHnmsMMc82
    SOL 6N4oHgM7isGqLp7nYyb1q2oMX9MDPE936qxj2k4NTkUg
    SOL 7jp1PzqWQ672gMYQxMjad2ygwyNen8p8YFnebRFarF2L
    SOL 7QcKZuMmc9SYUsUji2h1oS4tEBcpJvhkCKur4CRiNjhL
    SOL 84MGPkSCToH2ShqgWyuV5qm3QU1xR8QQQDTunYBxXJUb
    SOL 8gvRJyf7uAqj81aG6xnXxxgzLYKRfmhaRMuqoSbifFNA
    SOL 8kqBfbYZAe5ie2xGjfUrrjSazRTXfJjDUdVZ5hL9CrKL
    SOL 8pYp8w6SBtY7PntBPf2AhDnq4sznKn16KLTBWuusp2qs
    SOL 8VWiu28Hvy74paVJhDsdxMx5mGAgy8W3qafNZAwpfTUy
    SOL 9EPNhaBjHD3orVsuELMfA6xiCYN2PYKPe8ryngr28kks
    SOL 9ofrHG5pz9CQre8PBjpsCWWkEVaLTkBcumULGN5HZEjV
    SOL 9r9n3k82QyrsDftf5PN9c9vuntaKGeJjNpYKuVvPhwmZ
    SOL AqiHAfzQGJDLNB6i3rfa1UoVrHQ7QFFbrGvZm93mckAT
    SOL BPkdwmGrYTFZ5KmA7MX2VgYKyEGA71YdbChLs9hTmhYW
    SOL BwkWsxoK8aLF6gCxr5Waw1HYCrtaXuY4Lt6QHPZfDjxW
    SOL C8Abfuxci9Rf5GFvZqaKQPR13H9uAWNUG1DDyasqK7CQ
    SOL CfjGxhkx9SvNATeGQySghf1j9DvoNmnuk6JWZMEPGjLc
    SOL CNUqMDLgFR6St7Ke4d7vV5uAJ6Df5GmzeXYccwaSSUZY
    SOL CYSuCdch3oeZ1PZMpHcVTNxk3c3f44cNi9PGEoaJGqHW
    SOL Dg7ktbKczDXiPdFLm3dvg4j2PUwVL7Eru29TbtLgEUko
    SOL DoC9N9Y4xnH8QswXka3R33fxFzfZ5FizgairAG1hDf4n
    SOL Dw6iDUbrdB2vbygeDKREZnk9q6YCrS7y6qgC6Vy1wfKD
    SOL E4e5jwBH3PS2CxHK9PXM4WCGEXn33SR1rpsBPa9dNQ4w
    SOL E82T1tETvaeYNwfbmu1nD9FXSJwADp97oPv1DByKL16W
    SOL EQcP1iYVHFRGkE86vyAu1qk7Ur25r189N5UhRRex5JgF
    SOL FmnWfXiX3UpPZnckcK3T16EB3EJKM5vMeRACMr1mHw3V
    SOL Fz1JEKcF2cnRZXS33ZA2BrwM4kKpzUa2X4c3fTFpRqiE
    SOL G3XUNN4N671gLjHtanVjZzV3W7NuE57X3zeWD6xEVG5p
    SOL GB1AjAmm7xpeVzAPGqHkusBbLVweKrV2GLbLGyCceT7F
    SOL GnxsETZkvEX5kw1jBxwrMQM7bakvjyuWrS1L4FwFsGTZ
    SOL HhVLrHg49qnog7iHCmmSSbExMUSLUQFLFefErTJjG9GR
    SOL hmowmhpFCy5n9pCWJh1xxymxQFRKaKbfX4kqLkfoaoC
    SOL HSsxUPWpUKznQUjowyJk64tgAd1VKKXV2hxbBQr6eMn9
    SOL NFDz2kKL3kJ6UMsLzGcDiXtEdz7snpzGWFLdAXkydkK
    SOL rk2wNyKs6oVTgY7nNpo6aqMdtkvATw6yvYPAM9vVoW9
    SOL S3khcJNkziv56rR2euHozoJcDeVaHTLq6PBokwPJJQY
    SOL uBc716WjpmPanurBBYpAggB6KoRTuf2yZEUozRwD1SQ
    SONIC 6MUR29ZLV1KdQnFzKFiJLDFmN78u4Z49GCK435zrRX8X
    SONIC 9J8qcaXeFN3EnHJygHDDhjmSVXup4dMWnBicqYq3w9a6
    SONIC GyaA8gPQWVkgBoUTq22TP15ey1WCZsRUvpfTHHgHSWGi
    SONIC HDA11mQomYABCS9i8LByyfD6f9jeUp3msaUESUR2p3kR
    SONIC TQd7YMEWuiCiu1TrHatCbKgC91QsrPpFVqEzYGj6WkD
    SOON 3Jeoz5HnZjYBkqmSxCubR7KvumKiU7gEhVpJ6KVMZgGi
    TRUMP 26WVK8wNvfWLzia6TJ1FDr14MPEPobJ8D4Ej429BYj9j
    TRUMP 7eKKvYXhQWtYn7fH8Yx5qtp2XGvah5n3itdf7KqD962G
    TRUMP 9FUCeNpxYtwUyJaUkrH2jnJxmWRgetMoKt8SYHwK45a4
    TRUMP 9zAvrJwPNmGWEzmcnLxkhLPNg56mH25Hjw2aUk3nNXvS
    TRUMP BTHukU8jKW1ki2dPz4wtuzrWS4dLLT5PYTVDPHSvQDz6
    TRUMP BzNQvMRMsD3TQJY6X4CF9JrMombWQ5HY4cgbkYTNHLay
    TRUMP Eqb7oimZW177Vp6oBCC51v6g9EHQgaxYRVXqrSLijK6w
    TRUMP F4osEpfSfej5vV2HvgkmQwHokFkgygdThZJjcHDWQ1Rv
    TRUMP Fyy5XLnbKELjxZrRhUUHATtNgV6ncUMf97EX2uCagUgd
    TRUMP G2NdxLJpg7zX4RHCvY8HjGdQBZHb2yGSh4VccicoNNyK
    USDC ALRhVMZqxYu7ta8hWCogn9XJPA76yegdMkxaMEtMtXQ1
    USDC E4U5p7qYLfhT7VdDX2wLEkPKR14mJ6pj3rQKthm1Cce1
    USDC htCit23ZG1tr6Bmns3WjCWm1aEPWtb1GCzCzpBrCJ6u
    W 4P2imzomuxd9fCUrtuwbQheMP3hRufHTszBA3QVta4nK
    W 7dHRYepCQGrjWUn24P7Yoz6qF6gASTQt7vehmBWf9SX5
    W EPz1Y5LDjPC5jotEUCkVXo57UVDFgUs3izq6u5mdaZqP
    W Hf3wVdQ4o9D81nEHJALAN3nVjmLWAr5cebvk3Bod5uC9
    W HfSAASc8CuU8D1xgwhvp6VLqgQavA7QgrQLFwtE65kzz
    """
    
    addresses: Set[str] = set()
    
    # Iterate through raw data line by line for parsing
    for line in raw_ioc_data.strip().split('\n'):
        parts = line.split()
        
        # Validate [Symbol, Address] structure and extract the address
        if len(parts) >= 2:
            # Extract and store only the wallet address field, excluding the token symbol.
            # Take the last element of the list to handle potential format variations (e.g., extra spaces)
            addresses.add(parts[-1])
            
    return addresses