import numpy as np
import sqlite3, random, logging, codecs
# pandas, scikit_learn and scipy are not permitted

LOG_FORMAT = ('%(levelname) -s %(asctime)s %(message)s')
logger = logging.getLogger( __name__ )
logging.basicConfig( level=logging.INFO, format=LOG_FORMAT )
logger.info('logging started')

if __name__ == '__main__':
    # Loading database
    conn = sqlite3.connect( 'my_database.db')
    readHandle = codecs.open('train_100k_withratings.csv', 'r', 'utf-8', errors = 'replace' )
    listLines = readHandle.readlines()
    readHandle.close()
    
    #Converting to Numpy Array
    n_list = [] 
    count = 0
    item_ratings = {}
    for line in listLines:
        clean = line.strip()
        a, b, c, d = clean.split(',')

        if b not in item_ratings:
            item_ratings[b] = {a: c}
        else: 
            item_ratings[b][a] = c
        

        row = [int(a), int(b), float(c)]
        n_list.append(row)
        
    n_array = np.array(n_list, dtype=object)
    print(n_array[0])
    print(n_array[0][2])




    c = conn.cursor()
    c.execute( 'CREATE TABLE IF NOT EXISTS example_table (UserID INT, ItemID INT, Rating FLOAT, PredRating FLOAT)' )
    conn.commit()
    c.execute( 'DELETE FROM example_table' )
    conn.commit()
    

    #TODO: Actual similarity code should be here
    for strLine in listLines:
        if len(strLine.strip()) > 0 :
            listParts = strLine.strip().split(',')
            if len(listParts) == 4 :
                c.execute( 'INSERT INTO example_table VALUES (?,?,?,?)', (listParts[0], listParts[1], listParts[2], random.random() * 5.0) )
            else:
                raise Exception( 'failed to parse csv : ' + repr(listParts) )
        conn.commit()
    
    c.execute( 'CREATE INDEX IF NOT EXISTS example_table_index on example_table (UserID, ItemID)' )
    conn.commit()

    # run SQL to compute MAE
    c.execute('SELECT AVG(ABS(Rating-PredRating)) FROM example_table WHERE PredRating IS NOT NULL')
    row = c.fetchone()
    nMSE = float( row[0] )

    logger.info( 'example MAE for random prediction = ' + str(nMSE) )

    # run SQL to compute MAE against a fixed average rating
    c.execute('SELECT AVG(ABS(Rating-3.53)) FROM example_table WHERE PredRating IS NOT NULL')
    row = c.fetchone()
    nMSE = float( row[0] )

    logger.info( 'example MAE for user average of 3.53 prediction = ' + str(nMSE) )

	# close database connection
    c.close()
    conn.close()



